#!/usr/bin/env python3
"""How much does the grader's verbosity allowance change the results?

The matcher accepts an answer that contains every token of the key and adds at
most a fixed number of its own tokens. That number is a choice. A memory arm
that cites the document it just read writes longer answers than one that guesses,
so a tight allowance would quietly penalise exactly the behaviour under test --
the kind of grader artefact that turns into a wrong conclusion.

This recomputes both rounds at several allowances. If the numbers barely move,
the allowance is not load-bearing and the results do not depend on a knob I
picked. If they move a lot, the results do depend on it and that has to be said.

    python3 code/grader_sensitivity.py
"""

import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analyze as A  # noqa: E402
import analyze_real2 as R2  # noqa: E402  (carries the item-exclusion list)

SLACKS = (0, 3, 6, 10, 20, 50)


def grade_slack(ans, exp, slack):
    """`analyze.grade` with the verbosity allowance as a parameter."""
    a = A.clean(ans)
    e = A.clean(exp)
    if not a:
        return 0
    if e in ("yes", "no"):
        # The yes/no branch never had an allowance; leave it alone so this
        # comparison isolates the one rule being varied.
        return A.grade(ans, exp)
    at, et = A.toks(a), A.toks(e)
    if not et:
        return 0
    if at == et:
        return 1
    if set(et) <= set(at) and len(at) <= len(et) + slack:
        if not A.negates(a, e):
            return 1
    if len(e) >= 4 and len(a) <= len(e) + slack + 14:
        if re.search(r"(?<![a-z0-9])" + re.escape(e) + r"(?![a-z0-9])", a) \
                and not A.negates(a, e):
            return 1
    return 0


def score(paths, keys, slack, key_field):
    hit = tot = 0
    for f in paths:
        for line in open(f):
            r = json.loads(line)
            key = keys.get(r.get(key_field), {}).get("answer")
            if key is None:
                continue
            tot += 1
            ans = r.get("answer") or ""
            if str(r.get("rc")) == "0" and (grade_slack(ans, key, slack)
                                           or A.eq_ok(ans, key)):
                hit += 1
    return 100.0 * hit / tot if tot else 0.0


def main():
    # Main table: one file per arm, keys indexed by `fid` (repo::category) so
    # instances of the same fact share one key.
    main_keys = json.load(open(os.path.join(ROOT, "data", "answers.json")))
    main_files = sorted(glob.glob(os.path.join(ROOT, "data", "*.jsonl"))
                        + glob.glob(os.path.join(ROOT, "data", "agents", "*.jsonl")))
    print("主表（%d 臂，%d 个键）" % (len(main_files), len(main_keys)))
    print("  %-6s %8s %8s %8s" % ("slack", "均值", "最低臂", "最高臂"))
    for s in SLACKS:
        vals = [score([f], main_keys, s, "fid") for f in main_files]
        print("  %-6d %7.1f%% %7.1f%% %7.1f%%" % (s, sum(vals) / len(vals),
                                                  min(vals), max(vals)))

    # Real-document round: per-condition means, exclusion as the analysis does it.
    real_keys = json.load(open(os.path.join(ROOT, "data", "real2", "answers.json")))
    print()
    print("真实文档轮（144 篇，6 轮）")
    print("  %-6s %8s %8s %8s" % ("slack", "smem", "agents", "none"))
    for s in SLACKS:
        row = []
        for arm in ("claude_smem", "claude_agents", "claude_none"):
            per = []
            for rep in range(1, 7):
                f = os.path.join(ROOT, "data", "real2", "rep%d" % rep, arm + ".jsonl")
                if not os.path.exists(f):
                    continue
                hit = tot = 0
                for line in open(f):
                    r = json.loads(line)
                    if r["id"] in R2.EXCLUDED:
                        continue
                    key = real_keys[r["id"]]["answer"]
                    tot += 1
                    ans = r.get("answer") or ""
                    if str(r.get("rc")) == "0" and (grade_slack(ans, key, s)
                                                   or A.eq_ok(ans, key)):
                        hit += 1
                if tot:
                    per.append(100.0 * hit / tot)
            row.append(sum(per) / len(per) if per else 0.0)
        print("  %-6d %7.1f%% %7.1f%% %7.1f%%" % (s, row[0], row[1], row[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
