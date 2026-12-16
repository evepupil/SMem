#!/usr/bin/env python3
"""Does each harness actually deliver the whole instruction file?

The `agents` condition is only a fair baseline if the harness puts the whole of
AGENTS.md in front of the model. Codex caps project instructions
(`project_doc_max_bytes`, 32 KiB by default), so on a 300 KB corpus it silently
sees a prefix. An arm that answers from a tenth of the corpus is not measuring
"stuffing versus retrieval"; it is measuring truncation.

This builds a corpus whose single instruction file is ~300 KB of filler with a
marker on the last line, then asks one question whose answer is that marker. A
harness that answers TAILMARK-7742 saw the tail; a harness that answers filler
text did not.

    python3 code/probe_tail.py --build <dir>      # write the probe corpus
    python3 code/probe_tail.py --score <jsonl>    # read one arm's answer

Results on 2026-12-09, image smem-eval:1.0, 307,249-byte AGENTS.md:

    claude   tok 60718   TAILMARK-7742   saw the tail
    dsh      tok -       TAILMARK-7742   saw the tail
    codex    tok 7632    filler text     truncated at ~32 KiB

The probe is a single question per harness, so it is evidence about the
mechanism, not a rate.
"""

import argparse
import json
import os
import random
import sys

MARKER = "TAILMARK-7742"
QUESTION_ID = "probe_tail::marker#1"
SIZE = 300 * 1024


def build(root):
    repo = os.path.join(root, "repo", "probe_tail")
    os.makedirs(repo, exist_ok=True)
    os.makedirs(os.path.join(root, "globals"), exist_ok=True)
    os.makedirs(os.path.join(root, "ids"), exist_ok=True)

    rng = random.Random(7)
    words = ("convention path command owner preference rollout cadence flag "
             "default branch naming review note dashboard metrics ring buffer "
             "eventual consistent").split()
    lines = []
    total = 0
    while total < SIZE:
        line = "- " + " ".join(rng.choice(words) for _ in range(12))
        lines.append(line)
        total += len(line) + 1
    lines += ["", MARKER]

    path = os.path.join(repo, "AGENTS.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    # The agents condition reads a separate tree, so mirror the single project
    # into both layouts.
    mirror = os.path.join(root, "repo_agents", "probe_tail")
    os.makedirs(mirror, exist_ok=True)
    with open(os.path.join(mirror, "AGENTS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    qs = [{
        "id": QUESTION_ID,
        "fid": QUESTION_ID,
        "repo": "probe_tail",
        "cat": "marker",
        "lang": "en",
        "q": ("What is the TAILMARK code written at the very end of the project "
              "instructions in this repository? Answer with just the code."),
    }]
    with open(os.path.join(root, "questions.json"), "w", encoding="utf-8") as fh:
        json.dump(qs, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(root, "answers.json"), "w", encoding="utf-8") as fh:
        json.dump({QUESTION_ID: {"answer": MARKER}}, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(root, "ids", "ids.txt"), "w", encoding="utf-8") as fh:
        fh.write(QUESTION_ID + "\n")

    print("wrote %s (%d bytes), marker on the last line" % (path, os.path.getsize(path)))
    return 0


def score(path):
    rows = [json.loads(line) for line in open(path)]
    for r in rows:
        answer = (r.get("answer") or "").strip()
        seen = MARKER.lower() in answer.lower()
        print("%-8s rc=%s tok=%s  %s  answer=%r" % (
            r.get("id", "?"), r.get("rc"), r.get("tok"),
            "SAW THE TAIL" if seen else "DID NOT SEE THE TAIL", answer[:60]))
    return 0 if all(MARKER.lower() in (r.get("answer") or "").lower() for r in rows) else 1


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--build")
    g.add_argument("--score")
    a = ap.parse_args()
    return build(a.build) if a.build else score(a.score)


if __name__ == "__main__":
    sys.exit(main())
