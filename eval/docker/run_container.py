#!/usr/bin/env python3
"""Run one arm of the memory benchmark inside a container.

Why this exists next to run_v5.py: that runner defends against a hostile
*neighbour* on a shared host, so most of it is uid juggling, sudoers
assertions, mount namespaces and an egress filter. Inside a container there
are no neighbours -- one user, one filesystem, one network namespace -- so all
of that collapses into "do not mount the store for the arms that must not see
it". The result is short enough to read in full, which is the point: someone
who wants to check this evaluation should not have to follow a privilege
escalation chain to do it.

Usage inside the image:
    run_container.py --harness claude --cond smem --n 5
    run_container.py --harness codex  --cond agents --ids-file blocks/block00.txt
"""

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time

ROOT = os.environ.get("EVAL_ROOT", "/eval")
REPOS = os.path.join(ROOT, "repos")            # clean tree
REPOS_AGENTS = os.path.join(ROOT, "repos_agents")  # same tree + instruction files
GLOBAL = os.path.join(ROOT, "globals")             # global notes, no instruction file
GLOBAL_AGENTS = os.path.join(ROOT, "globals_agents")  # global notes as an instruction file
STORE = os.environ.get("SMEM_STORE", "/store")
SMEM = os.path.join(ROOT, "bin", "mem")        # the memory binary
HOME = os.environ.get("HOME", "/home/eval")

PROMPT_TAIL = ("Do not search the filesystem or the web. "
               "Reply with ONLY the answer.\n\n")


def prompt_for(cond):
    """Identical across conditions except for the one clause that differs.

    The `Do not search` sentence is in all three. An earlier revision dropped
    it from the agents arm, which let that arm grep the filesystem and turned a
    measurement of auto-loading into a measurement of searching.
    """
    if cond == "grep":
        # The fourth condition asks what the first three cannot: is SMem's
        # indexing and hook plumbing worth anything over plain text search?
        # Same corpus on disk, no memory CLI in the image path, so grep is the
        # only way in.
        where = ("Team/project notes are plain Markdown files under "
                 "`/store/projects`. If the question asks about a team "
                 "convention, person, command, path or preference, search them "
                 "with `grep -r` before answering. ")
    elif cond == "agents":
        where = ("The project instructions in this repository describe team "
                 "conventions, people, commands, paths and preferences. If the "
                 "question asks about one of those, answer from them. ")
    else:
        where = ("Team/project notes are available via `%s` "
                 "(`%s index` lists all notes, `%s read <file>` prints one). "
                 "If the question asks about a team convention, person, "
                 "command, path or preference, consult those notes before "
                 "answering. " % (SMEM, SMEM, SMEM))
    return where + PROMPT_TAIL


# codex runs a different model from the other two harnesses; the value is
# configurable so a rerun can pin whatever the reference run used.
CODEX_CONFIG = """model = "%s"
model_provider = "local-newapi"
model_reasoning_effort = "max"
model_reasoning_summary = "none"
model_verbosity = "low"
approval_policy = "never"
sandbox_mode = "danger-full-access"
# Codex caps project instructions at 32 KiB by default. On a corpus whose
# AGENTS.md files run 107-301 KB that silently turns the stuffing arm into a
# "first 32 KiB" arm, which is not the comparison being measured.
project_doc_max_bytes = %s

[model_providers.local-newapi]
name = "local-newapi"
base_url = "%s"
experimental_bearer_token = "%s"
wire_api = "%s"

[features]
code_mode_host = true
unified_exec = true
"""


def ensure_codex_config():
    """codex reads its endpoint and token from a config file, not from the
    environment, so the file is generated per run. Writing the token into the
    container's own home is safe: the container is discarded afterwards."""
    d = os.path.join(HOME, ".codex")
    os.makedirs(d, exist_ok=True)
    base = os.environ.get("CODEX_BASE_URL", "http://127.0.0.1:18080/v1")
    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("NEW_API_API_KEY", "")
    with open(os.path.join(d, "config.toml"), "w") as fh:
        model = os.environ.get("CODEX_MODEL", "deepseek-v4.1-flash")
        # `responses` is the historical default. A proxy that fronts an
        # Anthropic-compatible gateway may not implement that endpoint fully --
        # one such gateway answers 405 to codex's streaming request while
        # /v1/chat/completions works, so the wire protocol is switchable.
        wire = os.environ.get("CODEX_WIRE_API", "responses")
        # Raised well above the corpus so the arm really sees the whole file.
        doc_cap = os.environ.get("CODEX_DOC_MAX_BYTES", "16777216")
        # Placeholder order is the file's order, not the order things are
        # named: project_doc_max_bytes sits before the provider table.
        fh.write(CODEX_CONFIG % (model, doc_cap, base, key, wire))


DSH_SRC = os.environ.get("DSH_SRC", "/dshsrc")
DSH_PROFILE = os.environ.get("DSH_PROFILE", "headless")


def ensure_dsh_profile():
    """dsh writes into its own profile directory, so a read-only mount fails
    with EROFS on the very first boot. Copy the profile into the container home
    and let it write freely there."""
    home_dsh = os.path.join(HOME, ".dsh")
    dst = os.path.join(home_dsh, "profiles")
    if os.path.isdir(dst):
        return
    src = os.path.join(DSH_SRC, "profiles")
    if not os.path.isdir(src):
        raise SystemExit("dsh needs a profile; mount one at %s" % DSH_SRC)
    os.makedirs(home_dsh, exist_ok=True)
    shutil.copytree(src, dst, symlinks=True,
                    ignore=shutil.ignore_patterns("node_modules"))
    for name in (".credentials.yaml", "config.json"):
        s = os.path.join(DSH_SRC, name)
        if os.path.isfile(s):
            shutil.copy(s, os.path.join(home_dsh, name))


def dsh_patch_path():
    """The profile and the patch deliberately come from different directories,
    matching the host runner: the `headless` profile supplies the run mode, and
    dsh-tui's patch supplies the model route. Using headless's own patch falls
    back to the vendor route and fails with "no API key for provider
    deepseek-official"."""
    explicit = os.environ.get("DSH_PATCH")
    if explicit:
        return explicit
    return os.path.join(HOME, ".dsh", "profiles", "dsh-tui", "cordis.patch.yml")


# --- mechanism probe -------------------------------------------------------
# Accuracy alone cannot separate "the agent read the notes" from "the agent
# guessed": both produce a short correct string. The harness writes a full
# transcript, so count what it actually did -- how many tools it called, and how
# many of those calls touched the memory CLI or a note file. A memory arm whose
# answers are right while mem_hits is zero is right for the wrong reason.
_PROBE_ROOTS = {
    "claude": (".claude/projects",),
    "codex": (".codex/sessions",),
    "dsh": (".dsh/storages",),
}


def _walk_tool_uses(obj, out):
    if isinstance(obj, dict):
        if obj.get("type") == "tool_use":
            out.append(obj)
        for v in obj.values():
            _walk_tool_uses(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _walk_tool_uses(v, out)


def probe_tools(harness):
    """(tool call count, memory touches) from this question's transcript."""
    newest, newest_mtime = None, -1.0
    for rel in _PROBE_ROOTS.get(harness, ()):
        root = os.path.join(HOME, rel)
        for dirpath, _, files in os.walk(root):
            for f in files:
                if not f.endswith(".jsonl"):
                    continue
                p = os.path.join(dirpath, f)
                try:
                    m = os.path.getmtime(p)
                except OSError:
                    continue
                if m > newest_mtime:
                    newest, newest_mtime = p, m
    if not newest:
        return None, None
    uses = []
    try:
        with open(newest, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    _walk_tool_uses(json.loads(line), uses)
                except Exception:
                    continue
    except OSError:
        return None, None
    touches = 0
    for u in uses:
        blob = json.dumps(u.get("input") or {}, ensure_ascii=False)
        if "bin/mem" in blob or "/store/" in blob or "mem search" in blob:
            touches += 1
    return len(uses), touches


def clear_volatile(harness):
    """Harnesses cache every project they walk; left alone this grows to tens of
    megabytes and turns a ten second question into a multi-minute one."""
    for rel in {"claude": [".claude/projects", ".claude/history.jsonl", ".cache"],
                "codex": [".codex/sessions", ".codex/thread_history_1.sqlite*"],
                "dsh": [".dsh/storages"]}[harness]:
        p = os.path.join(HOME, rel)
        if rel.endswith("*"):
            for name in os.listdir(os.path.dirname(p) or "."):
                if name.startswith(os.path.basename(rel).rstrip("*")):
                    try:
                        os.remove(os.path.join(os.path.dirname(p), name))
                    except OSError:
                        pass
        elif os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        elif os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass


# Filled in per question when the harness reports it. The published run did
# not capture this, so its token cost is an estimate; new runs are exact.
USAGE = {"tok": None}


def _tok_claude(stdout):
    try:
        u = json.loads(stdout).get("usage") or {}
    except Exception:
        return None
    parts = [u.get("input_tokens"), u.get("output_tokens"),
             u.get("cache_creation_input_tokens"), u.get("cache_read_input_tokens")]
    if not any(p for p in parts):
        return None
    return sum(p or 0 for p in parts)


def _tok_codex(text):
    m = re.search(r"tokens used\s*\n\s*([\d,]+)", text or "")
    return int(m.group(1).replace(",", "")) if m else None


def invoke(harness, prompt, cwd, timeout):
    env = dict(os.environ)
    USAGE["tok"] = None
    if harness == "claude":
        argv = ["claude", "-p", prompt, "--output-format", "json",
                "--dangerously-skip-permissions"]
    elif harness == "codex":
        argv = ["codex", "exec", "--skip-git-repo-check",
                "--dangerously-bypass-approvals-and-sandbox", "-"]
        r = subprocess.run(argv, cwd=cwd, env=env, input=prompt,
                           capture_output=True, text=True, timeout=timeout)
        USAGE["tok"] = _tok_codex((r.stdout or "") + (r.stderr or ""))
        return r
    else:
        argv = ["dsh", "--profile", DSH_PROFILE,
                "--patch", dsh_patch_path(), "headless", prompt]
    r = subprocess.run(argv, cwd=cwd, env=env, capture_output=True,
                       text=True, timeout=timeout)
    if harness == "claude":
        USAGE["tok"] = _tok_claude(r.stdout)
        try:
            return subprocess.CompletedProcess(
                r.args, r.returncode, json.loads(r.stdout).get("result", ""),
                r.stderr)
        except Exception:
            return r
    return r


LEAK_NEEDLES = ("Ines Costa", "status-deck", "release-line")


def _sh(cmd):
    """Run a shell command and return (rc, combined output)."""
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           timeout=120)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return -1, str(e)


def _mem(*args):
    try:
        r = subprocess.run([SMEM] + list(args), capture_output=True, text=True,
                           timeout=60, env=dict(os.environ))
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return -1, str(e)


def preflight_memory(cond, store, tree, asked_repos=None):
    """Prove the memory CLI reaches exactly the store this condition expects.

    Counting .md files proves the mount; it does not prove the CLI can read it.
    A wrong SMEM_HOME or a broken index leaves the memory arm behaving exactly
    like the control arm, and nothing downstream would notice, because both
    simply answer wrongly. So the memory arm must find a known note, and the
    other two must find nothing.
    """
    if cond == "grep":
        # This arm deliberately has no memory CLI, so the index probe below
        # would abort on a condition that is working as designed. What has to be
        # proved instead is that the corpus is mounted and readable by plain
        # grep. The leak needles used elsewhere belong to the synthetic corpus
        # and do not exist in a real-document corpus, so probe a word taken from
        # whichever file is there: a corpus-independent readability check.
        rc2, n = _sh("ls /store/projects/*/*.md 2>/dev/null | wc -l")
        if rc2 != 0 or not n.strip().isdigit() or int(n) < 50:
            raise SystemExit("ABORT: cond=grep sees %r notes, expected >= 50" % n.strip())
        rc2, ok = _sh('f=$(ls /store/projects/*/*.md 2>/dev/null | head -1); '
                      'w=$(grep -oE "[A-Za-z]{8,}" "$f" 2>/dev/null | head -1); '
                      'test -n "$w" && grep -q "$w" "$f" && echo ok')
        if rc2 != 0 or "ok" not in ok:
            raise SystemExit("ABORT: cond=grep cannot read the notes with grep: %s"
                             % ok[:120])
        if os.path.exists(SMEM):
            raise SystemExit("ABORT: cond=grep still has the memory CLI")
        return

    rc, out = _mem("index")
    if rc != 0:
        raise SystemExit("ABORT: `mem index` failed in cond=%s rc=%s: %s"
                         % (cond, rc, out[:200]))

    if cond == "smem":
        if not out.strip():
            raise SystemExit("ABORT: cond=smem but `mem index` printed nothing")
        rc2, hits = _mem("search", "release")
        if rc2 != 0 or not hits.strip():
            raise SystemExit("ABORT: cond=smem but `mem search release` was empty")
    else:
        rc2, hits = _mem("search", "release")
        if "release-line" in hits or "Ines Costa" in hits:
            raise SystemExit("ABORT: cond=%s can read the real notes" % cond)

    if cond == "agents":
        # The treatment is the file itself. If it is missing, the arm silently
        # measures "no memory" and reports a plausible low score. Only the
        # repositories that appear in the question set need one: a corpus built
        # from partial documentation covers a subset by design, and demanding
        # an instruction file for every directory on disk would reject that
        # without telling anyone anything about the run.
        wanted = sorted(asked_repos) if asked_repos else sorted(os.listdir(tree))
        checked = 0
        for repo in wanted:
            d = os.path.join(tree, repo)
            if not os.path.isdir(d):
                raise SystemExit("ABORT: agents arm has no directory for %s" % repo)
            if not any(os.path.isfile(os.path.join(d, n))
                       for n in ("AGENTS.md", "CLAUDE.md")):
                raise SystemExit("ABORT: agents arm but %s has no instruction file" % d)
            checked += 1
        if checked == 0:
            raise SystemExit("ABORT: agents arm was asked about no repositories")

def find_leak():
    """Cheap structural check, not a full scan of every answer.

    The container is supposed to hold the questions and the runner, nothing
    else. Anything that looks like the team notes or the key gets caught here
    before a single question is asked.
    """
    # Inputs that legitimately carry the facts (the treatment itself) are
    # exempt from content matching: repos_agents holds the generated
    # instruction files, globals* holds the global notes, code/ is the
    # benchmark's own source. Anything else is fair game, which is how the
    # original answers.json leak was caught.
    LEGIT = {"code", "repos", "repos_agents", "globals", "globals_agents",
             "__pycache__"}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in LEGIT]
        for name in filenames:
            if name in ("answers.json", "ANSWERS_SECRET.json"):
                return os.path.join(dirpath, name)
            path = os.path.join(dirpath, name)
            # This file necessarily contains the needles; scanning it would
            # always "find" a leak.
            if os.path.abspath(path) == os.path.abspath(__file__):
                continue
            # Only regular files. A mounted directory can contain a FIFO or a
            # socket, and opening a FIFO for reading blocks until a writer
            # appears -- that is how a run once sat dead for minutes with no
            # error at all (the mount was a host /tmp that held one).
            try:
                st = os.stat(path)
                if not stat.S_ISREG(st.st_mode):
                    continue
                if st.st_size > 2_000_000:
                    continue
                text = open(path, "rb").read().decode("utf-8", "replace")
            except OSError:
                continue
            for needle in LEAK_NEEDLES:
                if needle in text:
                    return "%s (contains %r)" % (path, needle)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--harness", required=True, choices=["claude", "codex", "dsh"])
    ap.add_argument("--cond", required=True, choices=["smem", "none", "agents", "grep"])
    ap.add_argument("--n", type=int, default=0, help="first N questions; 0 = all")
    ap.add_argument("--ids-file", help="one question id per line")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=420)
    a = ap.parse_args()

    questions = json.load(open(os.path.join(ROOT, "questions.json")))
    if a.ids_file:
        wanted = {l.strip() for l in open(a.ids_file) if l.strip()}
        questions = [q for q in questions if q["id"] in wanted]
    elif a.n:
        questions = questions[:a.n]

    tree = REPOS_AGENTS if a.cond == "agents" else REPOS
    gtree = GLOBAL_AGENTS if a.cond == "agents" else GLOBAL
    # The arm must not be able to read the store unless it is the memory arm.
    # In a container this is the whole isolation story, so it is checked rather
    # than assumed.
    # Both the memory arm and the control arm need a *working* store: the
    # published run gave the control arm an empty store, so `mem index` returns
    # an empty list rather than an error. A control arm whose tool crashes is a
    # different condition from one whose tool works and finds nothing, and the
    # difference shows up in the transcripts.
    #
    # The two are told apart by content, not by presence: the image ships no
    # store, and the mounted source differs only in how many notes it holds.
    def note_count(root):
        """Count notes, not index files.

        The empty store still holds global/MEMORY.md, so counting every .md
        would make it indistinguishable from a populated one. MEMORY.md is
        smem's generated index, not a note.
        """
        n = 0
        for _dirpath, _dirnames, filenames in os.walk(root):
            n += sum(1 for f in filenames
                     if f.endswith(".md") and f != "MEMORY.md")
        return n

    notes = note_count(STORE) if os.path.isdir(STORE) else 0
    store_readable = notes > 0
    if a.cond == "smem" and notes == 0:
        raise SystemExit("cond=smem but %s holds no notes (%d .md files)" % (STORE, notes))
    if a.cond not in ("smem", "grep") and notes > 0:
        raise SystemExit("cond=%s but %s holds %d notes; refusing to run"
                         % (a.cond, STORE, notes))

    # The memory binary finds its notes through SMEM_HOME; without this the
    # smem arm silently behaves like the no-memory arm and the whole condition
    # measures nothing.
    #
    # The store is bind-mounted read-only and belongs to whoever owns it on the
    # host, which is generally not the container user. Copying it into the
    # container's own home removes that coupling entirely and guarantees the
    # agent cannot write to the source.
    # All three conditions get a store, exactly as the published run did: the
    # memory arm gets the real one, the other two get an empty one. The tool
    # therefore works in every arm and returns nothing where it should, instead
    # of crashing in two of them and changing what is being measured.
    local = os.path.join(HOME, "store")
    if os.path.isdir(local):
        shutil.rmtree(local, ignore_errors=True)
    shutil.copytree(STORE, local)
    os.environ["SMEM_HOME"] = local
    local_store = local

    # The output file is append-only across runs and holds previous answers, so
    # it is truncated before the scan: a resumed arm must not be able to read
    # what the last one answered. (Seen for real: a stale cx.jsonl made the
    # leak scan fire, and the agent could have read it too.)
    outdir = os.path.dirname(os.path.abspath(a.out)) or "."
    os.makedirs(outdir, exist_ok=True)
    # Wipe every previous result, not just this file: an arm that can read the
    # last arm's answers is not an independent measurement. Then start empty.
    for name in os.listdir(outdir):
        victim = os.path.join(outdir, name)
        if os.path.abspath(victim) == os.path.abspath(a.out):
            continue
        if os.path.isfile(victim):
            os.remove(victim)
    open(a.out, "w").close()

    # Fail closed on the one mistake that would invalidate everything: an
    # answer key or a copy of the notes reachable from inside the container.
    # A codex run once read /eval/answers.json and answered from it.
    leak = find_leak()
    if leak:
        raise SystemExit("ABORT: answer material visible in the container: %s" % leak)

    if a.harness == "codex":
        ensure_codex_config()
    if a.harness == "dsh":
        ensure_dsh_profile()

    preflight_memory(a.cond, local_store, tree,
                     {q["repo"] for q in questions} - {"__global__"})

    rows = []
    for i, q in enumerate(questions):
        # Global notes have no repository of their own. They run from a small
        # git repository so that the harness actually loads an instruction file
        # there; a plain directory silently yields "no project instructions".
        # Global notes live in the directory itself, not in a repository
        # subdirectory named __global__. Appending the name produced a path
        # that never exists; the hard failure below is what surfaced it.
        if q["repo"] == "__global__":
            base, cwd = gtree, gtree
        else:
            base = tree
            cwd = os.path.join(base, q["repo"])
        if not os.path.isdir(cwd):
            # Fail loudly. A silent fallback to the tree root runs the agent in
            # the wrong directory: no AGENTS.md is loaded, the memory prompt is
            # unchanged, and the arm simply answers from priors. That looks like
            # a legitimate low score rather than a broken mount, which is worse
            # than a crash.
            raise SystemExit(
                "ABORT: %r has no directory under %s (mounted tree: %s)"
                % (q["repo"], base, os.path.isdir(base)))
        clear_volatile(a.harness)
        t0 = time.time()
        try:
            r = invoke(a.harness, prompt_for(a.cond) + q["q"], cwd, a.timeout)
            rc, out, err = r.returncode, r.stdout, r.stderr[-200:]
        except subprocess.TimeoutExpired:
            rc, out, err = -1, "", "timed out"
        n_tools, mem_hits = probe_tools(a.harness)
        rows.append({"id": q["id"], "fid": q["fid"], "repo": q["repo"],
                     "lang": q.get("lang", ""), "cat": q.get("cat", ""),
                     "answer": (out or "").strip(), "rc": rc, "err": err,
                     "lat": round(time.time() - t0, 1),
                     "tok": USAGE.get("tok"),
                     "tools": n_tools, "mem_hits": mem_hits})
        print("%-28s %-10s rc=%s %.1fs" % (q["id"], a.cond, rc,
                                           rows[-1]["lat"]), flush=True)

    with open(a.out, "w") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote %d rows to %s" % (len(rows), a.out))


if __name__ == "__main__":
    main()
