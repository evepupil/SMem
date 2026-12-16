#!/usr/bin/env python3
"""Render the benchmark notes into plain instruction files.

The published comparison answers "does SMem help?" but not the more useful
question "would a plain AGENTS.md / CLAUDE.md have done the same?". This script
produces exactly the same facts, as flat markdown, so a fourth condition can be
measured against both.

Design choices that keep the comparison fair:

  * The information content is identical to what the memory arms can retrieve:
    every project note plus every global note, nothing added, nothing dropped.
  * YAML frontmatter is stripped -- it is SMem bookkeeping, not team knowledge.
  * The facts appear in one undifferentiated list. Unlike SMem there is no
    index, so the agent cannot search; it can only read the whole file. That is
    the honest difference between the two approaches, not an artefact.
  * Files are written as both AGENTS.md and CLAUDE.md because codex and dsh look
    for the first and Claude Code looks for the second. Each harness reads its
    own convention, so neither gets a filename advantage.

Usage:
    python3 gen_agents_md.py --corpus corpus --repos repos.json --out /tmp/agents
"""

import argparse
import json
import os
import re
import sys

FM = re.compile(r"\A---\n.*?\n---\n", re.S)


def body(path):
    text = open(path, encoding="utf-8").read()
    text = FM.sub("", text, count=1)
    return " ".join(text.split())


def norm(repo):
    """SMem slugifies the repo name: every _ and . becomes -, and a hash is
    appended. tj_commander.js -> tj-commander-js-11347da4"""
    return repo.replace("_", "-").replace(".", "-").lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="corpus")
    ap.add_argument("--repos", default="repos.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep", default="",
                    help="dir holding <repo>_<file> originals to append to")
    a = ap.parse_args()

    projects = os.path.join(a.corpus, "projects")
    glob = os.path.join(a.corpus, "global")

    # Global notes apply to every repository.
    global_facts = []
    if os.path.isdir(glob):
        for name in sorted(os.listdir(glob)):
            if name.startswith("MEMORY.md") or not name.endswith(".md"):
                continue
            global_facts.append(body(os.path.join(glob, name)))

    dirs = {}
    for d in sorted(os.listdir(projects)):
        key = re.sub(r"-[0-9a-f]{8}$", "", d)      # drop the hash suffix
        dirs[norm(key)] = os.path.join(projects, d)

    repos = json.load(open(a.repos))
    os.makedirs(a.out, exist_ok=True)
    written = []

    for repo in repos:
        key = norm(repo)
        path = dirs.get(key)
        if not path:
            # Last resort: ignore separators entirely.
            flat = key.replace("-", "")
            for k, v in dirs.items():
                if k.replace("-", "") == flat:
                    path = v
                    break
        if not path:
            sys.stderr.write("warning: no corpus dir for %s (key %s)\n" % (repo, key))
        facts = []
        if path:
            for name in sorted(os.listdir(path)):
                if name.startswith("MEMORY.md") or not name.endswith(".md"):
                    continue
                facts.append(body(os.path.join(path, name)))

        lines = ["# Project instructions", ""]
        if global_facts:
            lines += ["## Team-wide conventions", ""]
            lines += ["- %s" % f for f in global_facts] + [""]
        if facts:
            lines += ["## This repository", ""]
            lines += ["- %s" % f for f in facts] + [""]
        if not global_facts and not facts:
            lines += ["No team notes recorded for this repository.", ""]

        text = "\n".join(lines)
        # Two repositories already ship their own instruction file upstream.
        # Replacing it would change those repositories relative to the runs that
        # produced the published numbers, so the generated notes are appended.
        # Each original is appended to its OWN name only: an earlier revision
        # stopped at the first hit and wrote date-fns' AGENTS.md into CLAUDE.md
        # as well, inventing a file the repository never had.
        texts = {"AGENTS.md": text, "CLAUDE.md": text}
        if a.keep:
            for name in ("AGENTS.md", "CLAUDE.md"):
                src = os.path.join(a.keep, "%s_%s" % (repo, name))
                if os.path.exists(src):
                    head = open(src, encoding="utf-8").read()
                    texts[name] = head.rstrip() + "\n\n" + text
        dest = os.path.join(a.out, repo)
        os.makedirs(dest, exist_ok=True)
        for name in ("AGENTS.md", "CLAUDE.md"):
            with open(os.path.join(dest, name), "w", encoding="utf-8") as fh:
                fh.write(texts[name])
        written.append((repo, len(facts), len(text)))

    # The __global__ condition has no repository of its own; the harness runs it
    # from the bench root, so it gets a file there containing only global notes.
    gdest = os.path.join(a.out, "__global__")
    os.makedirs(gdest, exist_ok=True)
    gtext = "# Project instructions\n\n## Team-wide conventions\n\n" + \
            "".join("- %s\n" % f for f in global_facts)
    for name in ("AGENTS.md", "CLAUDE.md"):
        with open(os.path.join(gdest, name), "w", encoding="utf-8") as fh:
            fh.write(gtext)

    for repo, n, size in written:
        print("%-28s %2d notes  %5d bytes" % (repo, n, size))
    print("\n%d repositories, %d global notes" % (len(written), len(global_facts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
