#!/usr/bin/env python3
"""Cross-model check: does the conclusion survive a different model?

The whole evaluation ran on deepseek-v4.1-flash. If the ranking of the three
conditions is an artefact of that one model, the result is about that model, not
about memory. This runs the same 20-question subset, same harness, same corpus,
same grading, against a stronger sibling (deepseek/deepseek-v4-pro) and puts the
two side by side.

Scope, stated up front because it bounds what this can support:

  - 20 questions, one repetition per condition
  - one question is 5 pp, so a two-question difference is 10 pp of noise
  - the same family, not another vendor. Every other model on the gateway
    answered Forbidden or had no channel, so "does it hold for GPT or Claude"
    is not answered here.

    python3 code/analyze_model_pro.py
"""

import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from analyze import grade, eq_ok  # noqa: E402

DATA = os.path.join(ROOT, "data", "model_pro")
REAL2 = os.path.join(ROOT, "data", "real2")
ARMS = ("claude_smem", "claude_none", "claude_agents")


def key_for(qid):
    keys = json.load(open(os.path.join(REAL2, "answers.json")))
    v = keys.get(qid) or {}
    return v.get("answer", "") if isinstance(v, dict) else v


def score(path, ids):
    rows = {}
    for line in open(path):
        r = json.loads(line)
        rows[r["id"]] = r
    ok = 0
    toks = []
    missing = []
    for qid in ids:
        r = rows.get(qid)
        if r is None:
            missing.append(qid)
            continue
        if r.get("tok"):
            toks.append(r["tok"])
        if r["rc"] == 0 and (grade(r.get("answer", ""), key_for(qid))
                             or eq_ok(r.get("answer", ""), key_for(qid))):
            ok += 1
    return ok, len(ids), missing, (int(statistics.median(toks)) if toks else None)


def main():
    ids = [l.strip() for l in open(os.path.join(DATA, "ids.txt")) if l.strip()]
    pro = {}
    for arm in ARMS:
        path = os.path.join(DATA, arm + ".jsonl")
        ok, n, missing, tok = score(path, ids)
        pro[arm] = (ok, n, tok)
        print("%-14s %2d/%d = %5.1f%%   token 中位 %s%s"
              % (arm, ok, n, 100 * ok / n, tok,
                 "" if not missing else "   缺 %d 题" % len(missing)))

    # Same 20 questions under the model the main round used, on the same
    # corpus. These rows are lifted out of the new round's per-rep records;
    # using the older published round here would compare two different corpora
    # and call it a model difference.
    flash = {}
    for arm in ARMS:
        per = []
        for f in sorted(os.listdir(os.path.join(DATA, "flash"))):
            if not f.endswith(arm.split("_")[-1] + ".jsonl"):
                continue
            fp = os.path.join(DATA, "flash", f)
            # A rep that has not finished yet is not a zero score, it is an
            # absent measurement.
            if sum(1 for _ in open(fp)) < len(ids):
                continue
            ok, n, _, _ = score(fp, ids)
            per.append(ok)
        if per:
            flash[arm] = (sum(per) / len(per), len(per), per)

    print()
    print("同 20 题、同一份新语料、flash（%d 轮）：" % (flash[ARMS[0]][1] if flash else 0))
    for arm in ARMS:
        if arm in flash:
            m, k, per = flash[arm]
            print("  %-14s %5.1f%%   各轮 %s" % (arm, 100 * m / len(ids), per))

    print()
    if flash:
        for arm in ("claude_none",):
            df = 100 * (flash[ARMS[0]][0] - flash[arm][0]) / len(ids)
            dp = 100 * (pro[ARMS[0]][0] - pro[arm][0]) / len(ids)
            print("smem 相对 none 的提升：flash %+.1f pp，pro %+.1f pp" % (df, dp))
        df = 100 * (flash[ARMS[0]][0] - flash[ARMS[2]][0]) / len(ids)
        dp = 100 * (pro[ARMS[0]][0] - pro[ARMS[2]][0]) / len(ids)
        print("smem 相对 agents 的差：  flash %+.1f pp，pro %+.1f pp" % (df, dp))
        print()
        if df > 0 > dp:
            print("注意：这一组换模型后次序翻转了（flash 上 smem 略高，pro 上 agents 高）。")
            print("20 题、单轮，一题就是 5pp；这只能说明「次序不稳定」，不能说明谁更好。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
