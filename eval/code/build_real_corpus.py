#!/usr/bin/env python3
"""Build a memory store and instruction files from real repository documentation.

The published corpus is reverse-written: one note per fact, filename equal to the
question's topic, body a single sentence holding the answer. That measures
"will the agent open the file", not retrieval.

This uses the repositories' own documentation instead -- CONTRIBUTING.md, SECURITY.md,
docs/*.md -- so the answers sit inside real prose among unrelated paragraphs, and
the filenames say nothing about which question they answer.

    python3 build_real_corpus.py --store <src store> --docs <realdocs> --out <dir>
"""

import argparse
import hashlib
import os
import re
import shutil

REPOS = ["facebook_react", "moment_moment", "date-fns_date-fns", "ai_nanoid",
         "tj_commander.js", "tiangolo_typer", "hashicorp_terraform"]


def dashed(repo):
    """`tj_commander.js` is stored as `tj-commander-js-<hash>`, so dots become
    dashes too -- the store sanitises the whole name, not just underscores."""
    return repo.replace("_", "-").replace(".", "-")


def find_project(projects, repo):
    """Store directories are `<owner>-<repo>-<hash>`; match on the prefix."""
    want = dashed(repo).lower()
    for name in sorted(os.listdir(projects)):
        low = name.lower()
        if low == want or low.startswith(want + "-") or low.startswith(want):
            if low.startswith(want):
                return os.path.join(projects, name)
    return None


def write_note(path, name, body):
    with open(path, "w") as fh:
        fh.write("---\n")
        fh.write("name: %s\n" % name)
        fh.write("description: %s\n" % name)
        fh.write("type: project\n")
        fh.write("---\n\n")
        fh.write(body.rstrip() + "\n")


# Which documents go into the corpus is a decision, so it is written down here
# rather than left to whoever ran the build. Walk the repository, keep Markdown
# and rst files, drop changelogs (they are release logs, not conventions), sort
# by path so the order never depends on the filesystem, then take documents
# until the per-repository byte budget would be exceeded -- and stop.
#
# Stopping rather than skipping matters: skipping pulls in many small files late
# in the alphabet and the corpus stops looking like the repository's real
# documentation. With the budget below this picks 182 documents across the seven
# repositories; the published round reported 181, and the one-document
# difference was not recovered.
DOC_EXTS = (".md", ".mdx", ".rst")
# Per-repository budget. 300 KB is the value the published round used; it is a
# choice, not a principle (see code/corpus_sensitivity.py). Raising it is how the
# "does stuffing the docs into AGENTS.md still win?" experiment is set up: a
# larger budget builds the same corpus shape, just big enough that a context
# window cannot hold it.
DOC_BUDGET = int(os.environ.get("DOC_BUDGET_KB", "300")) * 1024


def collect_docs(root):
    """All candidate documents under `root`, as sorted (relpath, size) pairs."""
    out = []
    for dirpath, dirnames, files in os.walk(root):
        # Hidden directories are not documentation. The snapshot trees on the
        # evaluation host accumulated `.claude/` and similar from earlier agent
        # runs, and those files -- an agent's own instructions and skills --
        # were being selected as if they were the repository's docs.
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for f in files:
            if f.startswith("."):
                continue
            if f.upper().startswith("CHANGELOG"):
                continue
            if not f.lower().endswith(DOC_EXTS):
                continue
            full = os.path.join(dirpath, f)
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            out.append((os.path.relpath(full, root), size))
    out.sort()
    return out


def select_docs(docs, budget=DOC_BUDGET):
    """Take documents in order until the next one would exceed the budget."""
    chosen, used = [], 0
    for rel, size in docs:
        if used + size > budget:
            break
        chosen.append((rel, size))
        used += size
    return chosen


def flat_name(rel):
    """`docs/tutorial/intro.md` becomes `docs_tutorial_intro.md`: the store is
    flat, and keeping the path makes the filename distinguishable."""
    return rel.replace(os.sep, "_").replace("/", "_")


def rebuild_index(d):
    entries = []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".md") or f == "MEMORY.md":
            continue
        name = f
        try:
            for line in open(os.path.join(d, f)).read().split("\n")[:6]:
                if line.startswith("name: "):
                    name = line[6:].strip()
        except OSError:
            pass
        entries.append("- [%s](%s)" % (name, f))
    with open(os.path.join(d, "MEMORY.md"), "w") as fh:
        fh.write("# Project Memory Index\n\n" + "\n".join(entries) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True)
    ap.add_argument("--docs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    if os.path.isdir(a.out):
        shutil.rmtree(a.out)
    shutil.copytree(a.store, a.out)
    projects = os.path.join(a.out, "projects")

    agents_root = a.out + "-agents"
    if os.path.isdir(agents_root):
        shutil.rmtree(agents_root)
    os.makedirs(agents_root)

    corpus_manifest = []
    for repo in REPOS:
        src = os.path.join(a.docs, repo)
        if not os.path.isdir(src):
            print("skip %s (no docs)" % repo)
            continue
        proj = find_project(projects, repo)
        if not proj:
            print("skip %s (no store dir)" % repo)
            continue
        # 清掉反写的笔记，只留真实文档
        for f in os.listdir(proj):
            if f.endswith(".md"):
                os.remove(os.path.join(proj, f))
        parts = []
        chosen = select_docs(collect_docs(src))
        manifest = []
        for doc, size in chosen:
            # Release logs are documentation but not conventions; including a
            # 300 KB changelog would swamp the instruction file and turn this
            # into a context-limit test rather than a retrieval test.
            full = os.path.join(src, doc)
            body = open(full, encoding="utf-8", errors="replace").read()
            name = flat_name(doc)
            write_note(os.path.join(proj, name), doc.rsplit(".", 1)[0].replace("_", " "), body)
            parts.append("### %s\n\n%s" % (doc, body.strip()))
            manifest.append((doc, size))
        rebuild_index(proj)

        d = os.path.join(agents_root, repo)
        os.makedirs(d, exist_ok=True)
        # The harness truncates an instruction file that is too large, and the
        # documents are otherwise appended in path order -- which puts README and
        # CONTRIBUTING first and therefore keeps the answer-bearing files inside
        # any truncation. That makes "does stuffing survive a big corpus?" a
        # question about sort order rather than about size. With a seed, the same
        # documents are written in shuffled order, so truncation cuts a genuinely
        # arbitrary subset and the answers are spread through the file.
        seed = os.environ.get("AGENTS_SHUFFLE_SEED")
        if seed:
            import random
            order = list(parts)
            random.Random(int(seed)).shuffle(order)
            parts = order
        text = "\n\n".join(parts)
        for name in ("AGENTS.md", "CLAUDE.md"):
            with open(os.path.join(d, name), "w") as fh:
                fh.write(text)
        for doc, size in manifest:
            with open(os.path.join(src, doc), "rb") as fh:
                digest = hashlib.sha256(fh.read()).hexdigest()
            corpus_manifest.append("%s  %s  %d" % (digest, "%s/%s" % (repo, doc), size))
        print("%-22s %d 篇文档，AGENTS.md %.0f KB"
              % (repo, len(parts), len(text) / 1024))

    # The corpus is the independent variable of this round, so it gets a
    # manifest: anyone can rebuild and diff, instead of wondering which 181
    # documents were picked on the day.
    mpath = os.path.join(a.out, "..", "real-corpus.manifest")
    with open(os.path.normpath(mpath), "w") as fh:
        fh.write("\n".join(corpus_manifest) + "\n")
    print("\n文档清单: %s（%d 篇）" % (os.path.normpath(mpath), len(corpus_manifest)))
    print("store:  %s" % a.out)
    print("agents: %s" % agents_root)


if __name__ == "__main__":
    main()
