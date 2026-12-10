#!/usr/bin/env python3
"""Static checks on the question / answer-key data.

These catch the class of defect that produced the real-documentation round's
`deps#1` item: its key was "pnpm install" while the question said "reply with
only the name", so a correct "pnpm" scored zero and the item had to be dropped.

    python3 code/check_data.py

Exit code 0 means every check passed. Any failure prints the offending item.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from analyze import grade, eq_ok  # noqa: E402

# Regression guards for defects that actually shipped. A generic "the question
# asked for a bare value" rule was tried first and produced too many false hits
# ("Ines Costa" and "go test" are bare values with a space in them), so these pin
# the exact cases instead.
REGRESSIONS = [
    # round, question id, the key as it must be, and an answer that must score
    ("real", "date-fns_date-fns::deps#1", "pnpm", "pnpm"),
    ("real2", "date-fns_date-fns::deps#1", "pnpm", "pnpm"),
]


def load_round(name):
    """Return (questions, answers) for a round directory, or (None, None).

    `name` is a subdirectory of data/; the main round lives directly in data/,
    so it is addressed with the empty string.
    """
    d = os.path.join(ROOT, "data", name) if name else os.path.join(ROOT, "data")
    qp = os.path.join(d, "questions.json")
    ap = os.path.join(d, "answers.json")
    if not (os.path.exists(qp) and os.path.exists(ap)):
        return None, None
    return json.load(open(qp)), json.load(open(ap))


def check_round(label, qs, keys):
    errs = []
    if qs is None:
        return errs
    ids = [q["id"] for q in qs]
    if len(ids) != len(set(ids)):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        errs.append(f"{label}: duplicate question ids {dup[:3]}")

    for q in qs:
        qid = q["id"]
        # the main round keys by fact id (`repo::topic`), not by question id
        # (`repo::topic#n`); rounds that ship one key per question use the id
        kid = q.get("fid", qid)
        if kid not in keys:
            errs.append(f"{label}: {qid} has no answer key (looked up {kid!r})")
            continue
        k = keys[kid].get("answer")
        if not isinstance(k, str) or not k.strip():
            errs.append(f"{label}: {qid} has an empty answer key")
            continue
        # the key must grade itself, and must reject an empty answer
        if not grade(k, k):
            errs.append(f"{label}: {qid} key {k!r} does not grade itself")
        if grade("", k):
            errs.append(f"{label}: {qid} key {k!r} accepts an empty answer")
        # normalisation must not change the verdict
        if not grade("  " + k.upper() + "  ", k):
            errs.append(f"{label}: {qid} key {k!r} is case/space sensitive")

    return errs


def main():
    total = 0
    errs = []
    # main round first: its questions.json sits directly under data/
    qs, keys = load_round("")
    if qs is not None:
        total += len(qs)
        errs += check_round("data/", qs, keys)
    for name in sorted(os.listdir(os.path.join(ROOT, "data"))):
        d = os.path.join(ROOT, "data", name)
        if not os.path.isdir(d):
            continue
        qs, keys = load_round(name)
        if qs is None:
            continue
        total += len(qs)
        errs += check_round("data/" + name, qs, keys)

    # regression guards
    for rnd, qid, want_key, want_answer in REGRESSIONS:
        qs, keys = load_round(rnd)
        if qs is None:
            continue
        q = next((x for x in qs if x["id"] == qid), None)
        if q is None:
            errs.append(f"{rnd}: regression item {qid} disappeared")
            continue
        k = keys[q.get("fid", qid)]["answer"]
        if k != want_key:
            errs.append(f"{rnd}: {qid} key is {k!r}, expected {want_key!r}")
        if not grade(want_answer, k):
            errs.append(f"{rnd}: {qid} no longer accepts {want_answer!r}")

    # the scale round reuses the main question set; verify ids line up
    sc = os.path.join(ROOT, "data", "scale", "claude_smem.jsonl")
    main_qs = os.path.join(ROOT, "data", "questions.json")
    if os.path.exists(sc) and os.path.exists(main_qs):
        want = {q["id"] for q in json.load(open(main_qs))}
        rows = [json.loads(x) for x in open(sc)]
        got = {r["id"] for r in rows}
        if got - want:
            errs.append(f"scale: {len(got - want)} ids not in the main question set")
        if len(rows) != len(want):
            errs.append(f"scale: {len(rows)} rows for {len(want)} questions")

    if errs:
        print(f"数据自检失败，{len(errs)} 项：")
        for e in errs:
            print("  -", e)
        return 1
    print(f"数据自检通过：{total} 道题，答案键自洽，无空键，无重复 id")
    return 0


if __name__ == "__main__":
    sys.exit(main())
