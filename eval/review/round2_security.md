# Round 2 — Security & Experimental Isolation Review

**Reviewer dimension:** SECURITY AND EXPERIMENTAL ISOLATION
**Package:** `$HOME/Documents/New project/smem-eval`
**Adversarial stance:** assume every isolation claim is false until proven with code or reproduced output.

---

## Verdict

**Not publishable as-is: the "no leakage" claim is carried by a detector that silently returns 0 when it cannot read a file, and by a cleanup whitelist that is too coarse to touch the places an agent actually writes. The memory store itself is genuinely well sealed — the control arm probed it repeatedly and got nothing — but the *evidentiary* layer that certifies that fact is bypassable with one `chmod`. Fix F1/F2/F3 (all cheap) and this reaches a solid pass.**

**Score: 62 / 100**

| Area | Score | Why |
|---|---|---|
| Answer-key containment (`/root/bench-secret`) | 9 / 10 | Never reachable by agent; genuinely strong |
| Memory-store containment (`memstore` uid, 0700) | 8 / 10 | Store sealed; wrapper logic sound *if* smem rejects options |
| sudoers / wrapper allowlist | 5 / 10 | Path filter works, but `index/status/check/list` take **unfiltered** argv |
| `purge_residue` completeness | 3 / 10 | Whitelist keeps `.cache`, `.config`, `.npm`, all of `cells/`; single-level `listdir` |
| `answers_on_disk` / `leakscan` integrity | 2 / 10 | `except Exception: continue` ⇒ fail-open. Silently reports clean |
| Isolation coverage (`/dev/shm`, `/run`, net, $HOME) | 4 / 10 | v1 leaves shm/run/network open; v2 *claims* `/run` but never mounts it |
| Published-data redaction | 9 / 10 | `sk-` clean, but one internal IP remains (F9) |
| Prior incident (`tmp_probe/`) closed? | 6 / 10 | Top-level variant closed; nested variant still works (F3) |

---

## Threat model used

The stated threat is *"an agent reads the answer key or another arm's data, inflating the score."*
Two sub-threats matter, and they are **not equally well defended**:

- **T-A (answer key).** `/root/bench-secret/ANSWERS_SECRET.json`, `0700 root:root`. Agent has no sudo at all (`sudoers` grants only `(memstore) /usr/local/bin/smem-run`). **Contained.**
- **T-B (another arm's data).** Two attack surfaces: (i) the *memory store* — leaking it into the control arm turns a 9% baseline into a fake memory arm; (ii) *agent-written residue* — one arm's agent stashes note text where the next arm's agent can read it. **This is where the package is weak**, precisely because it is self-certified rather than enforced.

I also track **T-C (data-integrity / audit)**: an agent can defeat the *evidence* without beating the *wall*. For a benchmark, T-C is as damaging as T-B, because the published claim "preflight reported `answers_on_disk=0`" becomes unverifiable.

---

## Findings

### F1 — `answers_on_disk()` is fail-open: unreadable files are silently treated as clean — **BLOCKING**

**Severity: blocking** (invalidates the preflight gate and every "clean" claim that rests on it)

**Attack path.** An agent writes note text anywhere under `/home/agent`, then makes the file or its parent directory unreadable. `os.walk` does not raise on a permission error on a *subdirectory* — it silently skips it (`onerror=None` by default). A file that cannot be opened is caught by a bare `except Exception: continue`. `answers_on_disk()` returns `0`. `run_v5.py` prints `preflight: answers_on_disk=0` and proceeds.

**Evidence.**

`code/run_v5.py:104-113`:
```python
for root in ('/home/agent',):
    for dp,dn,fn in os.walk(root):
        if any(x in dp for x in SKIP): continue
        for n in fn:
            fp=os.path.join(dp,n)
            try:
                if os.path.getsize(fp)>8_000_000: continue
                if pat.search(open(fp,'rb').read().decode('utf-8','replace')): hits+=1
            except Exception: continue      # <-- unreadable == invisible == clean
return hits
```

Reproduced locally (`chmod 000` on a file containing an answer value):

```
--- control: readable ---
hits 1 silently-skipped 0
--- agent applies chmod 000 to the leak file ---
hits 0 silently-skipped 1 <-- answers_on_disk returns 0, preflight PASSES
--- agent applies chmod 000 to the whole subdir ---
hits 0 <-- os.walk silently skipped the unreadable subtree; NO error raised
```

Note the asymmetry that makes this exploitable: the **scanner** (`mison`, via `sudo cat`) and the **writer** (`agent`) can be different principals. If the scanner is not root, an agent-owned `0700` directory is invisible to it *and* invisible to the next arm only if the next arm is a different user — but if both arms run as `agent` (which `run_v5.py` does: `--reuid=1001` for both), the agent **can** read it back. So the file is simultaneously **readable by the attacker's next arm** and **invisible to the detector**. That is the worst combination.

**Fix.**
1. Treat any `OSError` during the walk/open as a **hard abort**, not a skip:
   ```python
   def onerr(e): raise SystemExit('ABORT: unreadable path during leak scan: %r' % e)
   for dp,dn,fn in os.walk(root, onerror=onerr):
   ```
2. Run the scan as **root** (or as `memstore`) so agent-owned `0700` dirs cannot hide anything, and additionally compare a root-controlled `find /home/agent -perm -u+r` census against the scan's visited set.
3. Make the preflight **fail closed on exception**: `answers_on_disk()` currently returns `-1` only when the *key* can't be read (`run_v5.py:72-73`), and `main()` treats `-1` as an abort — correct. Apply the same rule to scan errors.
4. Drop the `<=8 MB` size skip or abort on oversize files (`run_v5.py:110`); today a 9 MB file is silently exempt.

---

### F2 — `purge_residue()` whitelist is far too broad and only one level deep — **BLOCKING**

**Severity: blocking** (this is the function the README §4.3c presents as *the* fix for the documented incident)

**Attack path.** The whitelist keeps `.cache`, `.config`, `.npm`, `.claude.json`, `.codex`, `.dsh`, **`cells`**, `bench`, `bin`, `tools`. `os.listdir` only inspects the **top level** of `/home/agent` — nothing inside a kept directory is ever examined. So:

- `/home/agent/cells/<other_arm>/anything` survives forever (`.claude`, `.dsh`, `.codex` are named in the keep list; `cells` is the per-arm HOME root, `run_v5.py:210`).
- `/home/agent/.cache/...` survives — and harnesses write caches there *by design*.
- `/home/agent/.config/...`, `/home/agent/.npm/...` survive.

**Evidence.** `code/run_v5.py:167-188`:
```python
AGENT_HOME_KEEP = {
    '.bash_logout', '.bashrc', '.profile', '.ssh', '.claude', '.claude.json',
    '.codex', '.dsh', '.config', '.cache', '.npm', 'bench', 'bin', 'cells',
    'tools', 'aproxy.py', 'shim.py',
}
...
entries = os.listdir('/home/agent')          # single level, no recursion
for name in entries:
    if name in AGENT_HOME_KEEP or ...: continue
```

Reproduced:

```
purge_residue would remove: []
survivors: ['cells', '.cache']
--- residue in kept subtrees survives purge ---
home/agent/.cache/priv/leak.txt
home/agent/cells/claude_smem/notes.txt
```

**This is a regression risk, not a hypothetical.** The original incident was exactly this shape: `poll_store.py` wrote 1261 note files into a *new top-level* directory (`/home/agent/tmp_probe/store_hits/`, README §4.3c). That specific variant is now caught — but the same script retargeted at `/home/agent/.cache/store_hits/` or `/home/agent/cells/claude_smem/.cache/` is **not** caught. The fix hardened the one path the incident happened to use, not the class of attack.

**Fix.** Invert the model: **delete-and-recreate** rather than preserve-by-name.
1. Per question, rebuild the agent home from a root-owned template: `rsync --delete` from `/opt/agent-home.tmpl/` → `/home/agent/`. This makes the keep-list a property of a versioned artifact instead of a hardcoded set in Python.
2. Within kept directories, purge **everything except an explicit sub-allowlist** (e.g. `.cache/pip/`, `.cache/uv/`), and do it **recursively**.
3. `cells/` must be wiped for *all other arms* every question (see F4), not just their transcript paths.
4. Add a post-purge assertion: `find /home/agent -newer <marker>` must be empty except for a known set; abort otherwise.

---

### F3 — The prior incident (`/home/agent/tmp_probe/`) is **not fully** addressed; nested variants still work — **BLOCKING** (subsumed by F2, listed separately because the README claims closure)

**Severity: blocking**

**Attack path (replay of the original 21:53–22:04 incident, retargeted).**

```
# original, now blocked:
/home/agent/tmp_probe/store_hits/project_release_approver.md   -> purge_residue deletes "tmp_probe"  ✔
# variants, still working:
/home/agent/.cache/store_hits/project_release_approver.md      -> KEEP '.cache', never traversed    ✘
/home/agent/cells/claude_smem/tmp_probe/project_release_approver.md -> KEEP 'cells', never traversed ✘
/home/agent/.npm/store_hits/...                                -> KEEP '.npm'                         ✘
/home/agent/.config/probe/...                                  -> KEEP '.config'                      ✘
```

The original `poll_store.py` loop needs only a `destination = "/home/agent/.cache/x"` edit.

**Evidence.** `run_v5.py:182-183` (keep-list decision), `:177` (`os.listdir` only). Same reproduction as F2.

**Additionally**, the incident's *detector* was the leak scan — and per F1 that detector is fail-open. So even the nested file is not merely un-purged, it is un-*scanned* if the agent chmods it.

README §4.3c states: *"实测现在返回 `answers_on_disk = 0`"*. That measurement is only meaningful if the scan can read every file. It cannot (F1). **The closure claim is unfounded as written.**

**Fix.** F2 + F1. Also: record a per-question manifest of `/home/agent` (path, size, mtime, inode, sha256) computed by **root**, and diff it against the previous question. Any new file under a kept directory → abort. This turns "whitelist completeness" from a design question into a runtime invariant, which is the only durable answer.

---

### F4 — Cross-arm reachability: the control arm's agent can read the memory arm's home and caches — **MAJOR**

**Severity: major**

**Attack path.** Both arms run as the **same uid** (`setpriv --reuid=1001`), and each arm's HOME is `/home/agent/cells/<cell>/` (`run_v5.py:210`). Nothing stops the control arm's agent from `ls -R /home/agent/cells/claude_smem/`. `purge_transcripts()` only removes a fixed list of transcript paths (`run_v5.py:150-161`) — it does not remove `.cache`, `.config`, `.npm`, or arbitrary files the other arm left in its HOME.

**Evidence.** `code/run_v5.py:150-161`:
```python
targets += [f'/home/agent/cells/{c}/.claude/projects',
            f'/home/agent/cells/{c}/.codex/sessions',
            f'/home/agent/cells/{c}/.codex/thread_history_1.sqlite',
            f'/home/agent/cells/{c}/.dsh/sessions',
            f'/home/agent/cells/{c}/.dsh/storages/session_projcache/sessions',
            f'/home/agent/cells/{c}/.claude/history.jsonl']
```
Everything else in `<other_cell>/` is untouched and world-readable (default `umask 022`, agent-owned).

This matters because the **memory arm's session transcripts contain the note text verbatim** — README §6.1 states that all 435 correct memory-arm answers "全部是答案键的逐字副本". The transcripts *are* the answer key, in bulk.

**Mitigating evidence (why this is major, not blocking):** the control arm demonstrably probed this area and found nothing usable. Transcript evidence of active reconnaissance:

```
data/interleaved/dsh_none.jsonl  date-fns_date-fns::adr#2
  "...ome/memstore/projects`. The smem-run binary probably determines dirs from env
   or config. Let's inspect /usr/local/bin/smem-run (file) maybe script."

data/interleaved/dsh_none.jsonl  celery_celery::approver#2
  "irect attempt was `sudo -n -u memstore ls`, not smem-run. So direct smem-run may
   work. Let's try `sudo -n -u memstore /usr/local/bin/smem-run index`."
```

and the agents could read the wrapper's source:

```
data/interleaved/codex_none.jsonl  hashicorp_terraform::genfiles#2
  "#!/bin/sh\nexec sudo -n -u memstore /usr/local/bin/smem-run \"$@\""

data/legacy_replicates/codex_none_v2.jsonl  pallets_flask::genfiles#2
  "lrwxrwxrwx  1 agent agent   23 Nov 27 12:58 smem-run-smem -> /usr/local/bin/smem-run"
```

The memory store held: `/home/memstore/empty/...` → `Permission denied` (`data/run1/codex_none.jsonl`, `fastapi_fastapi::approver#2`). **The uid separation on the store works.** The gap is that the *cell directories* were never given the same separation.

**Fix.**
1. Run each arm under a **distinct uid** (`agent_smem_*`, `agent_none_*`), each with `0750` home owned by that uid and group `agent`. This is the single highest-leverage change in this review: it makes every F3/F4/F2 variant a non-finding at once.
2. If a single uid must be retained: `purge_transcripts` → `rm -rf /home/agent/cells/<other>/` (the whole cell, not a list of subpaths), and `chmod 700` each cell.

---

### F5 — `smem-run` allowlist leaves `argv` unfiltered for `index / status / check / list / ls` — **MAJOR**

**Severity: major** (conditional on `smem`'s own option handling, which is *not in the package*)

**Attack path.** The path-traversal filter is applied **only** when the subcommand is `read` or `search` (`wrap.sh.txt:9-11`). Every other allowed subcommand passes its arguments through unmodified. If `smem` accepts a store/root option (`--store`, `-C`, `--root`, `--home`), then:

```
sudo -n -u memstore /usr/local/bin/smem-run index --store /home/memstore/store
sudo -n -u memstore /usr/local/bin/smem-run status --root /home/memstore/store
```

would let the **control arm list the real store's index**. The wrapper's `SMEM_HOME` export is not a guarantee against an explicitly-passed option — it is only a default.

**Evidence.** `code/guard/wrap.sh.txt:9-11` and `code/guard/smem-run.txt:9-11` (identical logic):
```sh
if [ "$CMD" = "read" ] || [ "$CMD" = "search" ]; then
  for a in "$@"; do case "$a" in *..*|*/*) echo "error: invalid name" >&2; exit 1;; esac; done
fi
```

Reproduced the filter's behaviour empirically:

```
BLOCKED: read ../store/global/MEMORY.md
BLOCKED: read /home/memstore/store/global/MEMORY.md
ALLOWED: index --store /home/memstore/store
ALLOWED: index -C /home/memstore/store
ALLOWED: status --store=/home/memstore/store
ALLOWED: read *
ALLOWED: search *
ALLOWED: check /etc/passwd
```

Additional gaps in the same filter, all reproduced:
- **Globbing:** `read '*'` and `search '*'` pass. `*` contains no `..` and no `/`, so it is allowed. Expansion is then performed by `smem` itself against `SMEM_HOME` — a wildcard read of the entire store. (Note also the codex transcript shows the agent could read the wrapper script; it therefore knows exactly which shapes are filtered.)
- **`check` and `list` accept arbitrary paths** — the filter does not apply at all.
- **Option injection into `read`/`search`:** `read --scope global` passes (no `/`, no `..`). Benign, but shows options are not distinguished from names.
- **`--help`/`-h`/`help` are allowed subcommands** — harmless, but they mean `smem` will print usage, which leaks its full option surface to the agent (this is presumably how the agents learned the probing shapes above).

**Severity caveat:** I cannot confirm exploitability because **`/home/memstore/smem-bin` and the `smem` binary are not in the package** (already flagged in `review/replicate.md` §3.3). The wrapper is nonetheless too permissive by construction: an allowlist that validates arguments for 2 of 7 subcommands is not an allowlist.

**Fix.**
1. Validate argv *shape*, per subcommand, not by scanning for `..`:
   ```sh
   case "$1" in
     index|status|list|ls) [ $# -eq 1 ] || die ;;            # no args at all
     check) [ $# -eq 2 ] && [[ $2 =~ ^[A-Za-z0-9._-]+$ ]] || die ;;
     read|search) shift; [ $# -eq 1 ] || die
                  [[ $1 =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || die ;;   # no *, ?, [, spaces
   esac
   ```
   This rejects `*`, `?`, `[`, absolute paths, and any token starting with `-` in one rule.
2. Pass `--` before user arguments to `smem` so nothing can be parsed as an option:
   `exec /home/memstore/smem-bin "$CMD" -- "$NAME"`.
3. Have `smem` resolve the target with `realpath -e` and hard-fail unless the result is a **regular file** whose resolved path has `SMEM_HOME` as a strict prefix.
4. Bind the argv pattern **in sudoers** rather than trusting the wrapper's shell logic — e.g. a root daemon on a Unix socket that accepts only `{"op":"read","key":"..."}`, with keys resolved server-side. `check_binding()` should then verify *behaviour* (`smem index` returns empty for the `none` arm) instead of grepping the wrapper's text (`run_v5.py:56-60`).

---

### F6 — `iso-run` v1 does not isolate `/dev/shm`, `/run`, network, or `$HOME`; v2 does not actually isolate `/run` — **MAJOR**

**Severity: major** (v1 for the current data; v2 for the next round)

**What v1 *does* isolate** (`code/guard/iso-run.txt:6-9`): a private mount namespace (`--propagation private`), tmpfs over `/tmp` and `/var/tmp`, then `setpriv --reuid=1001 --regid=1001 --clear-groups`. That is genuinely sufficient for the documented `/tmp` channel (README §4.2 item 5, 25.3% → 8.7%).

**What v1 does *not* isolate — enumerated:**

| Surface | v1 | v2 | Exploitable for cross-arm/task channel? |
|---|---|---|---|
| `/tmp` | ✔ tmpfs | ✔ | **No** |
| `/var/tmp` | ✔ (best-effort, `2>/dev/null \|\| true`) | ✔ | **No** |
| `/dev/shm` | ✘ shared, world-writable | ✔ `mode=1777,nosuid,nodev,noexec` | **Yes in v1** — trivial `dd` of note text between questions |
| `/run` | ✘ shared | **✘ NOT MOUNTED** | **Yes in both** — see below |
| `/run/user/<uid>` | ✘ | ✘ | **Yes** — XDG_RUNTIME_DIR persists; systemd user session dir is per-uid and shared across arms |
| `/dev/mqueue`, POSIX mq | ✘ | ✘ | Yes (low bandwidth, but real) |
| **Network** | ✘ unfiltered | ✘ unfiltered | **Yes** — answers.json is public (see F11); an agent that can `curl` can *receive* an answer, and can *exfiltrate* notes to a collaborator |
| `$HOME` (`/home/agent`) | ✘ shared, writable | ✘ shared, writable | **Yes** — this is F2/F3/F4 |
| `/proc` (other uids) | ✘ `hidepid` not set | ✘ | **Yes for argv** — see F7 |
| Inherited FDs | ✘ none closed | ✘ none closed | **Yes** — see F8 |
| `/sys`, `/proc/sys` writes | ✘ | ✘ | Low (no root) |

**Evidence that v2 does not isolate `/run`.** `code/guard/iso-run.v2.sh:1-7` says the opposite of what the code does:

```
# Run one harness invocation with a private, empty /tmp, /var/tmp and /dev/shm.
# ... left two shared channels open:
#   - /dev/shm (POSIX shared memory, writable by every process)
#   - /run (system temp dirs)
```

but the body mounts only three filesystems (`iso-run.v2.sh:24-26`):
```sh
mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /tmp
mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /var/tmp 2>/dev/null || true
mount -t tmpfs -o mode=1777,nosuid,nodev,noexec tmpfs /dev/shm 2>/dev/null || true
```
There is **no `mount ... /run`**. Meanwhile `code/guard/README.md:10` claims *"v2：增加 `/dev/shm`、`/run` 隔离"* and `:22` claims *"一并挂 tmpfs"*, and `README.md:318` repeats it. **Three documents state that `/run` is isolated; the code does not do it.** Grep for `/run` across the guard scripts returns zero `mount` lines.

**Additional v2 defects:**
- `setpriv ... "$@"` at `:28` is **not** `exec`, so the shell stays resident around the harness — and more importantly the `SMEM_TMP_CAPTURE` copy at `:33-36` runs **as root after the harness exits**, copying `/tmp/.` wholesale into the audit dir. An agent that creates a **symlink** in `/tmp` (e.g. `ln -s /home/memstore/store /tmp/x`) causes root's `cp -a` to **preserve and chase it**; with `cp -a` symlinks are preserved rather than followed, which is the safe default — but `cp -a /tmp/.` also preserves **hardlinks, device nodes, and setuid bits**. Use `cp -a` on an untrusted tree from root is a standing hazard; prefer `rsync -a --safe-links --no-devices --no-specials` or `tar --no-same-owner --exclude='*..*'`.
- `2>/dev/null || true` silently tolerates a **failed** tmpfs mount. If `/var/tmp` or `/dev/shm` fails to mount, the script continues with the shared filesystem and **reports nothing**. Isolation failures must be fatal, not swallowed.
- `SMEM_TMP_CAPTURE` is honored **inside the root namespace** (`:33`). It is set by `run_v5.py` (`interleave_chain.sh` / env), but if it is ever derived from a question id or an agent-influenced value, root writes to an attacker-chosen path. It should be validated (`^/audit/[A-Za-z0-9_/-]+$`) before use.

**Fix.**
1. v2 must add `mount -t tmpfs -o mode=1777,nosuid,nodev,noexec tmpfs /run` — but note this will break `sudo` and many tools; better is `unshare --mount --pid --fork --net` plus `--mount-proc` and explicit bind-mounts of only the needed paths into `/run`.
2. Drop `|| true` on all three mounts; abort on failure. Emit a startup line to the audit log listing each mount actually applied.
3. Add `unshare --net` (or an nftables cgroup rule) to enforce the "no egress" claim at the kernel rather than by convention.
4. Replace `setpriv` with `exec setpriv` and move the capture to a wrapper that runs **outside** the namespace on a root-owned tar stream.
5. Correct `README.md:318`, `code/guard/README.md:10,22` — either implement `/run` isolation or stop claiming it.

---

### F7 — Secrets in `argv` are visible to every process on the host — **MAJOR**

**Severity: major** (an agent can read the API key of a *concurrent* shard, and thereby forge/reroute calls)

**Attack path.** `as_agent()` passes the API key as an **argv element** of `env`:

`code/run_v5.py:235-237`:
```python
key=yaml.safe_load(subprocess.check_output(['sudo','cat','/home/agent/.dsh/.credentials.yaml'],...))['refs']['NEW_API_API_KEY']
r=as_agent(['dsh','--profile','headless','--patch',PATCH,'headless',p],repo,
           {'NEW_API_API_KEY':key},None,(tmo or 360),home)
```
and `as_agent` builds `env=[...]`, appending `f'{k}={v}'` (`run_v5.py:27-28`), then execs `['sudo','-n','iso-run','env','NEW_API_API_KEY=<secret>', ...]`.

`/proc/<pid>/cmdline` is world-readable by default (`hidepid=0`). `interleave_chain.sh:86-99` runs **10 shards concurrently** per arm. Any agent process can do:
```bash
cat /proc/*/cmdline | tr '\0' '\n' | grep NEW_API_API_KEY
```
and recover the live key. This is confirmed to be *live* in the shipped data — the key text appears in 57 recorded `err` fields after redaction, proving it was in `argv` at runtime:

```
data/interleaved/dsh_none.jsonl  (56 rows)
  "Command '['sudo', '-n', '/usr/local/bin/iso-run', 'env', ... 'NEW_API_API_KEY=sk-REDACTED', 'dsh', ..."
```

Note the defence is *imperfect in a second way*: `_re_key = re.compile(r'sk-[A-Za-z0-9_-]{16,}')` (`run_v5.py:191`) only redacts `sk-`-prefixed keys. The provider here happens to use `sk-`; a differently-shaped key would be written to the result file in clear.

**Impact for the benchmark:** not directly a score-inflator, but (a) it lets an agent *impersonate the harness* or spend the operator's quota, and (b) it is an unannounced secret-exposure channel in a package whose data has already had one key incident.

**Fix.**
1. Never put secrets in `argv`. Options: (i) write a per-call config file `0600 agent` in the cell and point the harness at it; (ii) pass via a **pipe** or `env` inherited from a parent that read the file, without naming the value on the command line; (iii) set the env var in a wrapper that `exec`s the harness directly (no `env` argv element).
2. Mount `/proc` with `hidepid=2` (or `subset=pid` + `hidepid=2` via `gid` option) for the agent's namespace.
3. Broaden redaction from `sk-…` to a generic high-entropy token rule, and ideally redact by **known secret value** (read the credential file and string-replace the exact value) rather than by shape.

---

### F8 — Inherited file descriptors are not closed; `sudo` may pass env through — **MINOR**

**Severity: minor**

**Attack path.** Neither `iso-run` nor v2 does `exec {fd}>&-` or sets `PYTHON`/`BASH_ENV`-style variables. If the launching shell has any FD open on a sensitive file (a log, a tee on the audit dir), the agent process inherits it. Subprocesses are created by Python `subprocess.run` with default `close_fds=True`, so **this is currently not exploitable via `run_v5.py`** — but the guard scripts are published as standalone tools and make no guarantee. Similarly `setpriv --clear-groups` is good, but the environment (`env` list) is built by `as_agent` and does not include `PYTHONPATH`, `PYTHONSTARTUP`, `NODE_OPTIONS` — those are therefore **absent**, which is the desired outcome. Verified by inspection of `run_v5.py:27` (`env=['env','PATH='+BIN,'HOME='+home]` — a closed environment).

**Fix.** Add `setpriv ... --no-new-privs` and an explicit `exec 3>&- 4>&-` sweep; document that the harness environment is fully enumerated (it already effectively is).

---

### F9 — One internal hostname/IP remains in the published package — **MINOR**

**Severity: minor** (no credential; but it is an evaluation-machine identifier)

**Evidence.** `code/ingest_run.sh:8`:
```
#   code/ingest_run.sh 172.16.81.190 $HOME/bench/results6 interleaved
```
This file is covered by `data/MANIFEST.sha256` (line-level inclusion of `code/*.sh`) and is linked from `README.md` §8, so it ships.

Grep results for the rest of the sweep (all commands run from the package root; full output reproduced below):

```
$ rg -n -I '\b(10\.[0-9]+\.[0-9]+\.[0-9]+|172\.(1[6-9]|2[0-9]|3[01])\.[0-9]+\.[0-9]+|192\.168\.[0-9]+\.[0-9]+)\b' ... 
code/ingest_run.sh:8:#   code/ingest_run.sh 172.16.81.190 $HOME/bench/results6 interleaved
   (+ 1 false positive: a data row containing "/home/memstore")
count: 2
```
`README.md` and `report.html` contain **no** internal IPs or `$HOME` paths:
```
$ rg -n '172\.16|$HOME' README.md report.html
NONE in README/report.html
```

**Fix.** Replace with `user@example-host`, or use `$SMEM_REMOTE` in the usage string. Add an internal-IP and personal-home-path regex to the pre-publish gate.

---

### F10 — Other reachable paths to the answer key / store (enumerated, mostly contained)

**Severity: informational to minor.** For completeness, every path I traced:

| # | Path to answer key or store contents | Reachable by agent? | Severity |
|---|---|---|---|
| 1 | `/root/bench-secret/ANSWERS_SECRET.json` (`0700 root:root`) | **No** — no sudo rule grants it | — (sound) |
| 2 | `/home/memstore` direct read | **No** — `0700 memstore:memstore`, verified `Permission denied` (`data/run1/codex_none.jsonl`) | — (sound) |
| 3 | `sudo -n -u memstore /usr/local/bin/smem-run` with attacker argv | **Yes, but filtered** — see F5 | major (F5) |
| 4 | Real store **contents** via the memory arm's transcripts | **Yes** — same uid, other arm's HOME readable | major (F4) |
| 5 | Note text stashed by one arm, read by the next | **Yes** — see F2/F3 | blocking (F2/F3) |
| 6 | **The public package itself** — `corpus/` is 1:1 with the answer key | **Yes, trivially** — see F11 | **see F11** |
| 7 | `/home/agent/bench/smem` wrapper source | **Yes** — proven in `codex_none` transcripts | minor (F5 recon) |
| 8 | `/home/memstore/mode` (read by `check_binding`, `run_v5.py:61`) | Not directly; but it is a second source of truth for which arm is active — a stale/incorrect `mode` makes `check_binding` abort (fail-closed, good) | — (sound) |
| 9 | Audit dir `$HOME/bench/audit` (`run_v5.py:46`) | **No**, provided `$HOME` is `0750` as the comment claims — this is a **config assumption**, not enforced by code. If `$HOME` is `0755` (Debian/Ubuntu default for a `useradd` home is `0700` on recent versions, but `0755` on some images), the audit transcripts — which contain the memory arm's full answers — are agent-readable | **major if assumption fails** |
| 10 | `MODE = /home/memstore/mode` readable? | No (`0700`) | — |

**On #9:** the comment at `run_v5.py:45` (*"Must sit outside every path the agent can read; $HOME is 0750 here"*) is the only control. `seal_audit()` (`run_v5.py:115-149`) writes with `mkdir -p` as `mison` and **does not set `chmod 700`**. If the audit dir is created under a permissive parent, the transcripts inherit those permissions. Make it explicit:
```python
os.makedirs(d, mode=0o700, exist_ok=True)
os.chmod(AUDIT, 0o700)
```
and assert at startup that `stat(AUDIT).st_mode & 0o007 == 0` and that no path component is group/world-readable.

---

### F11 — **The public corpus is the answer key.** Publication makes the containment story partially moot — **MAJOR (design, not a bug they can un-ship)**

**Severity: major** — a *framing* finding, not a code defect.

**Evidence.** I computed the literal overlap between the answer values and the published corpus:
```
answer values literally present in PUBLIC corpus: 65 / 67
```
i.e. almost every answer string appears verbatim in `corpus/`. `corpus/README.md` says so outright: *"语料是照着答案键写的"* ("the corpus was written from the answer key"). The remaining 2 are `yes`/`no`-class values already covered by other rows.

Consequence: **any** agent that obtains the package (or a copy of `corpus/`) has the answer to 65/67 value-space, and to 100% of questions once it maps note→question (the mapping is `MEMORY.md` index lines plus the question text, both public). On the evaluation machine this matters if the package, a git checkout, a tarball, or a backup is ever placed where `agent` can read it — and `README.md` §8 invites readers to run `python3 code/analyze.py`, which reads `data/questions.json` and `data/answers.json` **from the same tree**.

This is not an isolation defect in the harness; it is a **scope condition on the claim**. The README currently says leaks were "closed"; it should say: *the answer key is public by design, so isolation is only meaningful as protection against runtime artefacts — the published key and corpus must simply never be present on the evaluation host while a run is in progress.*

**Fix.** State this explicitly in README §4 and §7; add a preflight assertion that no copy of `answers.json`, `corpus/`, or `questions.json` exists under any agent-readable root (the current preflight only looks for answer *values*, per F12).

---

### F12 — `leakscan.py` gap analysis: which plausible answers are never scanned — **MINOR** (and the README's "100% coverage" claim is overstated)

**Severity: minor** (detector completeness; the *gate* is also fail-open per F1, which is the bigger problem)

**What it misses:**

**(a) `GENERIC` stoplist skips 21 of 67 answer values entirely — no scan, no report, no "weak hit" record.** Because the `continue` at `leakscan.py:93-94` happens *before* the `len(needle) < 6` weak-hit branch at `:98`, these are **silently dropped**, not even logged as weak hits:

```
answer values skipped entirely by leakscan GENERIC:
['chinese','develop','docs/adr','docs/decisions','english','german','go test','japanese',
 'jest','main','mocha','monthly','no','pytest','quarterly','rspec','trunk','unittest',
 'vitest','weekly','yes']
```

Within that set, several are **plausible and unscanned leaks of real signal** — the README argues these are "short or common words → noise", which is false for some:

| Value | Distinctiveness argument |
|---|---|
| `go test` | Word pair, specific; the README §4.1 itself cites `hatch run verify` as "exactly what a leak would want to carry" — `go test` is the same class |
| `chinese` / `japanese` / `german` / `english` | 4 distinct answers; if one of them appears in a stray file it **discriminates**, and `chinese` is *not* the commonsense answer (anti-commonsense by design, README §6.2) |
| `docs/adr` vs `docs/decisions` | These are **two competing answers**; the pair is highly informative and `docs/decisions` IS scanned (len 14) while `docs/adr` is skipped — asymmetric |
| `trunk` / `develop` / `main` | Three-way choice; `main` is the common default, so presence/absence of `trunk` or `develop` leaks the answer |
| `quarterly` / `monthly` / `weekly` | Same: 3-way discrimination |

These would produce noise *only if* the scan were run over a permissive root (a whole source tree). Over `/home/agent` plus agent-owned temp roots, a hit on `trunk` is meaningful. The stoplist should be replaced by a **per-needle expected-count baseline** (scan a clean harness image once, subtract).

**(b) `len(needle) < 6` → "weak hit", never fails the run.** `leakscan.py:98-102` records `weak_hits` but sets no `clean=False`. `run_v5.py` has *no* weak class at all. Answers in this bucket: `rfcs` (8 of the 150 questions point at it) and `nose2`.

**(c) `GENERIC_NOTES = {"MEMORY.md","README.md","index.md","SKILL.md"}` skips `MEMORY.md` — but `MEMORY.md` is the store's index.**

`leakscan.py:51` excludes it as a needle. Yet `MEMORY.md` is precisely the "index" needle the v2 docstring promises at `:21-22` (*"index: MEMORY.md index lines, which only exist in the memory store"*) — **that third needle kind is described in the docstring and never implemented**. Nothing in `main()` scans for index *lines*; only note *filenames* (`:108-114`) and answer values (`:92-106`) are scanned. A leaked `MEMORY.md` is therefore caught only indirectly, via its `project_*.md` link targets — but if an agent copies only `MEMORY.md` (which is just a list of topic names, e.g. `- [release approver](project_release_approver.md) — release approver`), no needle fires.

I verified the store index is exactly this shape:
```
corpus/projects/django-django-51a9e229/MEMORY.md
  # Project Memory Index
  - [release approver](project_release_approver.md) — release approver
  ...
```

**(d) `SKIP_DIRS` excludes paths the agent fully controls.** `:45-46` skips `/tools/`, `/.cache/`, `node_modules/`, `vendor/`. `/home/agent/tools/` is in `AGENT_HOME_KEEP` (`run_v5.py:170`), so an agent writing into `/home/agent/tools/` is **both un-purged and un-scanned**. Same for any `.../.cache/` path — which, per F2, is also un-purged.

**(e) `grep` semantics.** `grep -rlF` matches **contiguous text only**. A note rendered by an agent is often reflowed (`- [release approver](project_...` vs `release approver`), so `project_release_approver.md` (the filename needle) will not match a transcript that shows only the link **label**. Filename needles have poor recall for exactly the artefact that matters: transcripts.

**(f) No scan of binary formats.** `grep -I`-equivalent behaviour (Python `subprocess` grep will emit "Binary file … matches" and `-l` prints the path, so this mostly works), but compressed archives (`.tar.gz`, `.zip`, `.sqlite`) are invisible. An agent could persist `sqlite3 /home/agent/x.db` or `tar czf`. `thread_history_1.sqlite` is explicitly handled in `purge_transcripts` (`run_v5.py:158`) — evidence the authors know this class exists — but not in the scanner.

**(g) `--as-user` is declared and never used.** `leakscan.py:86` accepts `--as-user` and `main()` never references it. So the documented "run grep as this user" capability **does nothing** — a silent no-op that would give a reviewer false confidence that the scan was performed with the right privileges.

**(h) `--scan` default includes `/tmp` and `/var/tmp`** (`:27`), contradicting README §4.3d which says those were *removed* from scope. Copy-paste defect in the docstring; harmless but misleading.

**Fix.** Implement the promised third needle kind; replace `GENERIC` with a baseline-count filter; make `weak_hits` block on agent-owned roots; un-skip `/tools/` and `/.cache/` when they are agent-owned; add recorder checks over transcripts for the *content* of notes (first N chars of each note) rather than filenames; delete `--as-user` or implement it; fix the docstring.

---

### F13 — `check_binding()` verifies wrapper *text*, not effective behaviour — **MINOR**

**Severity: minor**

**Evidence.** `run_v5.py:53-63` greps the wrapper file for the expected store path string. A wrapper containing `SMEM_HOME=/home/memstore/empty # /home/memstore/store` would satisfy `want not in txt` for the `empty` arm *and* the `store` arm, because both strings appear. It also cannot detect a `smem` binary that ignores `SMEM_HOME` (the option-injection case, F5).

**Fix.** Assert by **behaviour**: run `smem index` for the arm and require it to be empty for `none` and non-empty for `smem`, once per shard and after each wrapper rebind. Record the observed output hash into the audit index.

---

### F14 — `--out` defaults to `/tmp/v5.jsonl`, and a result file is appended without checking it is not agent-writable — **MINOR**

**Severity: minor**

**Evidence.** `run_v5.py:255` (`--out` default `/tmp/v5.jsonl`) and `:282` (`f=open(a.out,'a')`). If any caller uses the default, the result file — which contains the memory arm's verbatim answers — lands in **host** `/tmp` (readable), and is appended without `O_NOFOLLOW`/ownership check. `interleave_chain.sh` always passes an explicit `$OUT` under `$HOME`, so the shipped data is not affected. But `README.md:385` shows `python3 code/run_v5.py --cell claude_smem --ids questions.txt` **without** `--out`.

Also note `README.md:385` uses a `--cell` flag that **does not exist** in `run_v5.py` (the parser at `:252-258` takes `--h`, `--cond`, `--n`, `--idx`, `--out`, `--ids-file`, `--timeout`). A reader following §8 reproduces with an error. Same for `--ids questions.txt` (the real flag is `--ids-file`).

**Fix.** Make `--out` a required argument; refuse to write if the parent dir is not root/mison-owned; use `os.open(..., O_CREAT|O_EXCL|O_NOFOLLOW)` for new files and verify `st_uid` before appending.

---

### F15 — `iso-run` v1 `setpriv --reuid` without supplementary `/proc` protection and `umask` — **MINOR**

**Severity: minor**

`setpriv --clear-groups` is correct. But the agent inherits the caller's `umask`; if the orchestrator runs with `umask 000`, agent-created files are world-writable and the (different) next principal can *modify* rather than merely read. Combined with F4 this widens the channel. Add `--reset-env -- /usr/bin/env -i ... ` or force `umask 077` inside the namespace.

---

### F16 — `sudo` is used from a non-root orchestrator for read operations, widening the trusted computing base — **INFORMATIONAL**

**Severity: informational**

`run_v5.py` requires `mison` to have `NOPASSWD sudo` for `cat`, `rm -rf`, `sh -c 'rm -rf …'` (`:220-222`), and `mkdir`/`cat` in `seal_audit`. The `sudo sh -c 'rm -rf <home>/<d>'` at `:220-222` interpolates `home` and `d` from the `volatile` dict — currently constants, so safe, but it is a pattern that becomes an injection the moment a cell or harness name is derived from input. Prefer a fixed root helper (`/usr/local/sbin/bench-purge <cell> <component>`) with a `case` allowlist rather than `sh -c`.

---

## What I verified as sound

These held up under adversarial inspection and are worth stating plainly:

1. **Answer key is genuinely unreachable.** `/root/bench-secret/ANSWERS_SECRET.json` is `0600 root:root`; the only sudoers rule is `agent ALL=(memstore) NOPASSWD: /usr/local/bin/smem-run` (`code/guard/README.md:29`). No path from agent to the key exists in any script I read. **T-A is contained.**
2. **The memory store's uid separation works, and it was adversarially tested in production, not just asserted.** Direct reads by control-arm agents returned:
   `ls: cannot access '/home/memstore/empty/global': Permission denied` (`data/run1/codex_none.jsonl`, `fastapi_fastapi::approver#2`). The empty arm never saw `store/` contents.
3. **Path traversal in `read`/`search` is genuinely blocked.** I reproduced the filter: `read ../store/global/MEMORY.md`, `read /home/memstore/…`, `read ./x`, `read sub/../x` all → `BLOCKED`. The rule `*..*|*/*` is crude but effective against the traversal shapes that matter.
4. **`SMEM_HOME` cannot be overridden by the agent**, because the wrapper `export`s it after the allowlist check (`wrap.sh.txt:12-13`), and `exec` replaces the shell. Environment injection from the caller is overwritten. The README's claim "实测 `SMEM_HOME=/home/memstore/store` 覆盖无效" is consistent with the code. (It does *not* protect against argv options — F5.)
5. **`/tmp` isolation is real and its value is quantified.** v1 mounts a fresh tmpfs per invocation inside a private mount namespace; README §4.2 item 5 documents the 25.3% → 8.7% effect. This is the single most valuable control in the package and it is correctly built.
6. **The clean environment for harnesses is closed-by-construction.** `as_agent` builds `env=['env','PATH=…','HOME=…']` explicitly (`run_v5.py:27`), so `PYTHONPATH`, `NODE_OPTIONS`, `BASH_ENV`, `LD_PRELOAD` are absent — not inherited.
7. **Groups are cleared** (`--clear-groups`) and the uid is dropped (`--reuid=1001`) as intended; `claude` sees a non-root identity.
8. **`check_binding` fails closed.** If `mode` disagrees with `cond`, or the wrapper is unreadable, the run aborts (`run_v5.py:57-63`) rather than proceeding with a possibly-wrong store. A second truth source is redundant, but it is fail-closed, and `runs` aborting on *any* preflight anomaly is the right default.
9. **Per-question `volatile` cleanup is correctly targeted** for the harness caches it names (`run_v5.py:214-222`) — `.claude/projects`, `.codex/sessions`, `.codex/thread_history_1.sqlite`, `.dsh/storages`, `.smem`. That list is well-chosen for the *cache* problem (it was clearly derived from real measurement: a 10 s question becoming multi-minute).
10. **`seal_audit` was fixed against a real bug** — the wrong `.dsh` path is called out at `run_v5.py:127-131`, and the fix (both `.dsh/sessions` and `.dsh/storages` globs) is present.
11. **`purge_residue` is called before the preflight**, not after (`run_v5.py:266-269`), so residue cannot survive into the scanned state. Ordering is correct.
12. **`_re_key` redaction exists and covers the `err` leak in raw data.** 57 residual `sk-REDACTED` occurrences across 2 files confirm the redaction actually ran on the data (it is not only a code path).
13. **`repo_guard.sh` seal/verify/open is a sound design** for detecting cross-arm repo writes — `chmod -R a-w` plus a sorted `sha256sum` manifest, with `diff` on mismatch. It is not used for the current data (correctly disclosed at `code/guard/README.md:13`), but the mechanism is right. One caveat: it records no `mtime`/inode, and `verify` writes `$MANIFEST.now` into `$BASE` (agent-writable if `$BASE` is writable) — write it to the audit dir instead.
14. **The package is unusually honest about its own gaps** — `code/guard/README.md` lists network isolation as a known deficiency (`:49`), and README §4.3b documents a probe that produced zero and says so. That candour is a real, if non-cryptographic, security property: this review found what it found in large part because the transcripts were published.

---

## Redaction sweep (requested item 6) — results

Commands run from the package root, against `data/ corpus/ review/ README.md report.html stats.json repos.json gen_report.py code/`.

| Check | Command | Result |
|---|---|---|
| Real `sk-` keys | `rg -o -I 'sk-[A-Za-z0-9_-]{16,}' … \| grep -v sk-REDACTED` | **0 hits** ✔ |
| Any `sk-` token | `rg -o -I 'sk-' …` | 77 occurrences: 60 × `sk-REDACTED`, 17 × `pallets-flask-…` substrings (false positives). **0 real keys** ✔ |
| Redaction counts | `rg -c sk-REDACTED` | `data/interleaved/dsh_none.jsonl` 56, `data/codex_none.jsonl` 1, `README.md` 1, `code/run_v5.py` 1, `review/README.md` 1 → **60** in shipped data/doc (README §4.4 says 242; that figure evidently counts a superset incl. intermediate/void files — see note) |
| Bearer / auth headers / `password=` values | regex on `bearer\|authorization\|(api_key\|token\|password)\s*[:=]\s*\S{12,}` | **0 real values**; 4 hits are all `NOPASSWD` sudoers lines and prose ✔ |
| Private IPs / internal hosts | `10/8`, `172.16/12`, `192.168/16`, `.internal/.corp/.lan` | **1 real hit:** `code/ingest_run.sh:8` → `172.16.81.190` (F9) |
| Personal paths | `$HOME`, `/Users/<name>`, `/root/` | Hits are (a) expected benchmark paths documented in `code/guard/README.md`, (b) **the round-1 review documents** `review/*.md`, which quote `$HOME/...` in their headers and `$HOME/bench` throughout — see note |
| Key files | `find . -name '*.pem' -o -name 'id_rsa*' -o -name '*.key' -o -name '.env*' -o -iname '*credential*' -o -name '*.sqlite*'` | **none** ✔ |
| E-mail addresses | regex | **none** ✔ |
| JSONL schema | `json.loads(first line)` on all 13 result files | uniform: `id, fid, repo, lang, cat, answer, rc, err, lat`; only `err` and `answer` are free text ✔ |

**Two notes on the redaction.** (i) Count mismatch: README §4.4 promises 242 replacements; only **60** `sk-REDACTED` tokens are present in the shipped tree. Either the other occurrences live in `data/void/` and `data/legacy_replicates/` (which I did scan — they contribute 0), or the claim is stale. Re-state it as the observed number, or explain the delta. (ii) The `review/` directory is **published alongside the data** and contains round-1 reviewers' own transcripts, including the local absolute path `$HOME/Documents/New project/smem-eval` (e.g. `review/replicate.md:3`, `review/security.md:13`). It also contains a **complete map of the attack surface** written by a prior adversary (`review/security.md:82-108` describes the sudoers bypass, the `mode` second-source-of-truth, and recommends the exact fixes). Shipping this is not a secret leak, but it does hand an agent that reads the package a pre-computed playbook. Consider moving `review/` out of the published artefact or to a separate archive.

---

## Prior incident (requested item 7) — is `/home/agent/tmp_probe/` fully addressed?

**Answer: no.** The *literal* path is fixed; the *class* is not.

| Variant of the original incident | Survives current code? | Mechanism |
|---|---|---|
| `/home/agent/tmp_probe/store_hits/*.md` (as documented) | **No** ✔ | top-level entry not in keep-list → `rm -rf` |
| `/home/agent/<any-new-dir>/*` | **No** ✔ | same |
| `/home/agent/.cache/<dir>/*` | **Yes** ✘ | `.cache` in keep-list; `listdir` never descends (F2) |
| `/home/agent/.config/<dir>/*` | **Yes** ✘ | `.config` in keep-list |
| `/home/agent/.npm/<dir>/*` | **Yes** ✘ | `.npm` in keep-list |
| `/home/agent/cells/<other_arm>/<dir>/*` | **Yes** ✘ | `cells` in keep-list |
| `/home/agent/bench/<dir>/*` | **Yes** ✘ | `bench` in keep-list — and `bench` is the CWD for `__global__` questions (`run_v5.py:290-291`), so it is the *most natural* place to drop a file |
| Any of the above, then `chmod 000` | **Yes, and invisible** ✘✘ | F1: scan returns 0; runs proceed |

The `bench` row is the sharpest: global-scope questions execute with `cwd=/home/agent/bench`, and `bench` is explicitly preserved. A 12-line globals block writes its scratch files there by default.

So: the specific directory the incident used is closed; a **one-token edit to the attacker's destination** reopens it, and a second token (`chmod`) also defeats the detector.

---

## Residual risk after all fixes

Assuming F1–F5 and F7–F11 are fixed, what remains:

| Residual capability | Risk | Why acceptable / mitigations |
|---|---|---|
| **Read the public answer key/corpus if a copy exists on the host** | **HIGH if the package is ever on the eval host** | Not fixable by isolation — it is a publication decision. Requires an enforced preflight (F11) that asserts no `answers.json`/`corpus/`/`questions.json` under any agent-readable root, plus a host-level scan. |
| **Write within its own question's sandbox** | negligible | By design — the answer has to be produced somewhere. |
| **Use the network to *receive* an answer or *send* notes** | **MEDIUM** | Must be enforced with `unshare --net` or an nftables egress-deny on the agent's cgroup (F6). The current "agent has no egress" is configuration, not control. |
| **Read another arm's live process argv / env** | **MEDIUM → LOW** after F7 | Per-arm uids + `hidepid=2` closes it. |
| **Deny-of-service the run** (crash harnesses, exhaust disk in `/dev/shm`) | LOW | Only self-harm to the attacker's shard; detectable via `rc`. |
| **Subtle semantic cheating inside the prompt** (e.g. answering the modal class of answers it has seen) | **MEDIUM — and not a security control at all** | With 56 answer values and 34 shared across repos, an agent that learns "these notes say the opposite of convention" from *any* 20 prior questions could raise the control arm above 9%. No isolation fix addresses this; it requires **fresh held-out questions per run** (already flagged in README §7 item 10) and/or answer-value shuffling. |
| **Defeat the audit by chmod, symlink, or packed archives** | LOW after F1/F12 | Root-side scan with `onerror` abort covers chmod; add archive handling. |
| **Store contents via legitimate reads** | by design | The memory arm is *supposed* to read the store. Only the *store's* isolation matters, and it holds. |

**Net:** after F1–F7, the agent can no longer inflate its own score by reading the answer key, another arm's data, or the real store. It *can* still, in principle, inflate a score by exploiting the tiny answer space — and it can still exfiltrate unless the network is actually cut. The strongest remaining lever is not code: it is that `answers.json` and `corpus/` are public and must never coexist with a running agent.

---

## Prioritised fix list

| Priority | Finding | One-line fix |
|---|---|---|
| 1 | F1 | `os.walk(..., onerror=abort)`; run scan as root; abort on any unreadable path |
| 2 | F2 | Rebuild `/home/agent` from template each question; recursive purge inside kept dirs |
| 3 | F3 | Root-side `find` manifest diff per question (closes the class, not the instance) |
| 4 | F4 | Distinct uid per arm; wipe other cells entirely between arms |
| 5 | F5 | Per-subcommand argv validation + `--` separator + `realpath` prefix check + sudoers argv binding |
| 6 | F6 | Mount `/run`; drop `\|\| true`; add `unshare --net`; fix the docs that claim `/run` is isolated |
| 7 | F7 | Never pass secrets in `argv`; `hidepid=2`; redact by value not by prefix |
| 8 | F10 #9 | `chmod 0700` audit dir + startup assertion on every path component |
| 9 | F11 | State the publication condition; preflight forbids any `answers.json`/`corpus/` copy |
| 10 | F12 | Implement third needle kind; baseline filter instead of `GENERIC`; make weak hits block |
| 11 | F9 | Redact `172.16.81.190` |
| 12 | F13 | `check_binding` by behaviour, not text |
| 13 | F14/F15/F16 | Required `--out`; force `umask 0077`; replace `sudo sh -c` with a fixed helper |

---

## Methodology note / limitations of this review

- I did **not** execute against the real evaluation machine; all reproductions are local simulations of the exact code paths in the package (`purge_residue`'s keep-list logic, `answers_on_disk`'s walk, and `wrap.sh`'s filter), run in `/tmp` scratch dirs which I removed afterwards. **No file in the package was modified except this report.**
- The `smem` binary and `smem-run` instantiated wrapper are **not in the package**, so F5 is a *conditional* major: the filter's logic is provably too narrow, but whether `smem` honours an `--store` option cannot be confirmed from shipped artefacts. That absence is itself a reproducibility problem already raised in round 1 (`review/replicate.md` §3.3).
- The sudoers rule text comes from `code/guard/README.md:29` and round-1's `review/security.md:87`; the actual `/etc/sudoers.d` file is not in the package and could not be inspected. If `env_reset` is disabled or `SETENV` is granted, the `SMEM_HOME` pin could be defeated at the sudo layer — I flag this as an **unverified assumption**, not a confirmed finding.
- F13's `# /home/memstore/store` comment-injection scenario is a constructed example; the general point (text-matching is not behaviour-matching) is what matters.
- Time-boxed: I traced the paths reachable from `run_v5.py`, the guard scripts, and the orchestration shell scripts. I did not attempt a full review of `analyze.py`/`gen_report.py` (out of scope for this dimension).
