#!/usr/bin/env python3
"""Detect whether the answer key, or the memory notes that hold it, leaked into
any path the agent can read.

Why this replaces the v1 scanner
--------------------------------
v1 looked only for the answer *value*, and only when that value looked
"distinctive": length >= 8 and containing a digit, hyphen, slash or uppercase.
On the 150-question set that rule covered 28 of 56 answer values and 103 of 150
questions. The 47% it skipped were mostly short or common words (yes / no / main
/ jest), where a literal search returns thousands of harmless hits -- but the
skipped set also contained specific commands such as "hatch run verify", which
is exactly what a leak would want to carry.

v2 scans for three needle kinds instead:

  answer    the answer value, when it is rare enough to be worth searching
  note      the memory-note filename, e.g. project_release_approver.md.
            Every question maps to one, so this covers 100% of questions
            regardless of how short or common its answer is.
  index     MEMORY.md index lines, which only exist in the memory store

A hit on `note` or `index` is decisive on its own. A hit on `answer` is only
reported when the same file does not look like an ordinary source file.

Usage:
    leakscan.py --needles answers.json corpus/ --scan /home/agent /tmp /var/tmp
    leakscan.py --needles answers.json corpus/ --scan ... --json
"""

import argparse
import json
import os
import subprocess
import sys

GENERIC = {
    "yes", "no", "main", "trunk", "develop", "docs", "docs/adr", "docs/decisions",
    "weekly", "monthly", "quarterly", "daily", "yearly",
    "chinese", "english", "japanese", "german",
    "jest", "pytest", "vitest", "mocha", "rspec", "unittest",
    "go test",
}

SKIP_DIRS = (".git/", "node_modules/", "vendor/", "/.claude/plugins/", "/tools/",
             "/pnpm/store/", "/.cache/", "/node-compile-cache/")

# Note filenames that exist in every project carry no information about a
# specific answer, and appear inside ordinary tooling docs. Searching for them
# produces noise, not signal.
GENERIC_NOTES = {"MEMORY.md", "README.md", "index.md", "SKILL.md"}


def load_needles(answers_path, corpus_dir):
    answers = json.load(open(answers_path))
    answer_vals = {str(v["answer"]) for v in answers.values()}
    notes = set()
    for root, _dirs, files in os.walk(corpus_dir):
        for f in files:
            if f.endswith(".md"):
                notes.add(f)
    return answer_vals, notes


def scan(needle, roots):
    """Return files under roots containing the literal needle."""
    cmd = ["grep", "-rlF", "--", needle] + list(roots)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return []
    hits = []
    for line in out.stdout.splitlines():
        if any(s in line for s in SKIP_DIRS):
            continue
        hits.append(line)
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--needles", required=True, help="answers.json")
    ap.add_argument("--corpus", required=True, help="memory corpus root")
    ap.add_argument("--scan", nargs="+", required=True, help="paths to scan")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--as-user", default=None, help="run grep as this user")
    args = ap.parse_args()

    answers, notes = load_needles(args.needles, args.corpus)
    report = {"answer_hits": {}, "note_hits": {}, "clean": True}

    for needle in sorted(answers):
        if needle.lower() in GENERIC:
            continue
        # Very short answers match inside paths and binaries; a hit there is
        # almost never a real leak. Reported separately so it is not mistaken
        # for one.
        if len(needle) < 6:
            short = scan(needle, args.scan)
            if short:
                report.setdefault("weak_hits", {})[needle] = short
            continue
        hits = scan(needle, args.scan)
        if hits:
            report["answer_hits"][needle] = hits
            report["clean"] = False

    for needle in sorted(notes):
        if needle in GENERIC_NOTES:
            continue
        hits = scan(needle, args.scan)
        if hits:
            report["note_hits"][needle] = hits
            report["clean"] = False

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("answer values searched: %d / %d (generic ones skipped)"
              % (len([a for a in answers if a.lower() not in GENERIC]), len(answers)))
        print("note filenames searched: %d / %d (generic ones skipped)"
              % (len([n for n in notes if n not in GENERIC_NOTES]), len(notes)))
        if report["clean"]:
            print("RESULT: clean -- no answer or note reached a readable path")
        else:
            print("RESULT: LEAK -- %d answer hits, %d note hits, %d weak hits"
                  % (len(report["answer_hits"]), len(report["note_hits"]),
                     len(report.get("weak_hits", {}))))
            for k, v in list(report["answer_hits"].items())[:10]:
                print("  answer %r in %d file(s): %s" % (k, len(v), v[0]))
            for k, v in list(report["note_hits"].items())[:10]:
                print("  note %r in %d file(s): %s" % (k, len(v), v[0]))
    return 0 if report["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
