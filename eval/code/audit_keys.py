#!/usr/bin/env python3
"""Is each answer actually obtainable from the shipped corpus?

An accuracy number is only meaningful if the answer was reachable. If a key
appears nowhere in the 144 documents, then no amount of retrieval helps: the
memory arm can only answer it by luck or by prior knowledge, and so can the
control arm. Those questions do not measure memory, they measure what the model
already knew.

This walks every question, looks for its key inside the documents shipped for
that repository, and sorts the set into:

  in-corpus      the answer string occurs in a document the memory arm can read
  absent         it does not -- the question is answerable only from priors

`absent` is not automatically a broken question. A famous project's home page
domain is prior knowledge for every arm at once, so it moves nobody. It becomes
a problem only if it differs across arms, which the per-arm breakdown shows.

    python3 code/audit_keys.py             # summary
    python3 code/audit_keys.py --detail    # one line per question
"""

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "real2")
CORPUS = os.path.join(DATA, "corpus")


def dashed(repo):
    """`tj_commander.js` -> `tj-commander-js`, matching the store directory."""
    return repo.replace("_", "-").replace(".", "-").lower()


def docs_for(repo):
    for d in glob.glob(os.path.join(CORPUS, "*")):
        if os.path.basename(d).lower().startswith(dashed(repo)):
            return sorted(glob.glob(os.path.join(d, "*.md")))
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detail", action="store_true")
    a = ap.parse_args()

    qs = json.load(open(os.path.join(DATA, "questions.json")))
    keys = json.load(open(os.path.join(DATA, "answers.json")))

    in_corpus, absent = [], []
    for q in qs:
        qid = q["id"]
        repo = qid.split("::")[0]
        key = keys[qid]["answer"]
        where = []
        for p in docs_for(repo):
            body = open(p, encoding="utf-8", errors="replace").read()
            if key.lower() in body.lower():
                where.append(os.path.basename(p))
        (in_corpus if where else absent).append((qid, key, where))

    print("答案在语料内 %d 题，不在语料内 %d 题（共 %d）"
          % (len(in_corpus), len(absent), len(qs)))
    if absent:
        print()
        print("不在语料内：")
        for qid, key, _ in absent:
            print("  %-38s 答案=%r" % (qid, key))
        print()
        print("这些题的分数来自模型先验，不是记忆。只要三个臂表现一致，它们不产生偏差；")
        print("差异如果集中在这些题上，那说明差异本身来自别的因素。")

    # Per-arm behaviour on the absent questions. If every arm scores the same
    # there, the question is neutral noise; if it differs, the difference is not
    # coming from memory.
    arms = ("claude_smem", "claude_none", "claude_agents")
    for arm in arms:
        files = sorted(glob.glob(os.path.join(DATA, "rep*", arm + ".jsonl")))
        files += sorted(glob.glob(os.path.join(DATA, "rep*", arm, arm + ".jsonl")))
        if not files:
            continue
        tot = hit = 0
        for f in files:
            rows = {}
            for line in open(f):
                r = json.loads(line)
                rows[r["id"]] = r
            for qid, key, _ in absent:
                r = rows.get(qid)
                if r is None:
                    continue
                tot += 1
                if r["rc"] == 0 and key.lower() in (r.get("answer") or "").lower():
                    hit += 1
        if tot:
            print("  %-14s 不在语料内的题 %d/%d 判对" % (arm, hit, tot))

    if a.detail:
        print()
        for qid, key, where in in_corpus:
            print("  %-38s %-24r %s" % (qid, key, where[0]))

    return 0


if __name__ == "__main__":
    sys.exit(main())
