#!/usr/bin/env python3
"""Compare the small-corpus run with the large-corpus one.

The published experiment has 12 notes per repository. The replication has ~1200.
Same 150 questions, same answers, same harness -- only the corpus size changes.
That isolates one question: does stuffing the notes into an instruction file
stop working once there are a thousand of them?

    python3 code/analyze_scale.py --scale <dir with claude_*.jsonl>
"""

import argparse
import collections
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze as an  # noqa: E402

ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data")
CONTAM = {"colinhacks_zod::branch#3", "global::style#3", "global::noverbose#2"}


def load(directory, name):
    path = os.path.join(directory, name + ".jsonl")
    if not os.path.exists(path):
        return None
    return [json.loads(l) for l in open(path) if l.strip()]


def score(rows, key):
    out = collections.Counter()
    toks = []
    for r in rows:
        exp = key[r["fid"]]["answer"]
        hit = bool(an.grade(r["answer"] or "", exp) or an.eq_ok(r["answer"] or "", exp))
        out["n"] += 1
        out["ok"] += hit
        if r["rc"] != 0:
            out["fail"] += 1
        if r.get("tok"):
            toks.append(r["tok"])
    out["acc"] = 100.0 * out["ok"] / out["n"] if out["n"] else 0.0
    out["tok_med"] = statistics.median(toks) if toks else None
    out["tok_sum"] = sum(toks) if toks else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", required=True)
    a = ap.parse_args()

    key = json.load(open(os.path.join(DATA, "answers.json")))

    print("=== 语料 12 条/仓库（已发布）")
    small = {}
    for name in ("claude_smem", "claude_none"):
        rows = load(DATA, name)
        rows = [r for r in rows if r["id"] not in CONTAM]
        small[name] = score(rows, key)
    rows = load(os.path.join(DATA, "agents"), "claude_agents")
    small["claude_agents"] = score([r for r in rows if r["id"] not in CONTAM], key)

    print("%-14s %7s %7s %9s %10s" % ("arm", "correct", "acc", "fail", "median tok"))
    for k, v in small.items():
        print("%-14s %3d/%-3d %6.1f%% %9d %10s"
              % (k, v["ok"], v["n"], v["acc"], v["fail"],
                 int(v["tok_med"]) if v["tok_med"] else "not recorded"))

    print("\n=== 语料 ~1200 条/仓库（本轮）")
    big = {}
    for name in ("claude_smem", "claude_none", "claude_agents"):
        rows = load(a.scale, name)
        if rows is None:
            continue
        big[name] = score([r for r in rows if r["id"] not in CONTAM], key)
    print("%-14s %7s %7s %9s %10s" % ("arm", "correct", "acc", "fail", "median tok"))
    for k, v in big.items():
        print("%-14s %3d/%-3d %6.1f%% %9d %10s"
              % (k, v["ok"], v["n"], v["acc"], v["fail"],
                 int(v["tok_med"]) if v["tok_med"] else "not recorded"))

    print("\n=== 规模变化的影响（acc 差值 / token 倍数）")
    for k in ("claude_smem", "claude_agents"):
        if k in small and k in big:
            d = big[k]["acc"] - small[k]["acc"]
            ratio = (big[k]["tok_med"] / small[k]["tok_med"]
                     if small[k]["tok_med"] and big[k]["tok_med"] else None)
            print("  %-14s acc %+.1f pp   token %s"
                  % (k, d, ("x%.1f" % ratio) if ratio else "不可比"))

    if "claude_smem" in big and "claude_agents" in big:
        print("\n=== 大规模下的两臂对比")
        s, g = big["claude_smem"], big["claude_agents"]
        print("  正确率差 %+.1f pp（agents − smem）" % (g["acc"] - s["acc"]))
        if s["tok_med"] and g["tok_med"]:
            print("  token 比 %.1f 倍（smem / agents）" % (s["tok_med"] / g["tok_med"]))

    out = {"small": {k: dict(v) for k, v in small.items()},
           "big": {k: dict(v) for k, v in big.items()}}
    dest = os.path.join(ROOT, "stats_scale.json")
    json.dump(out, open(dest, "w"), indent=1, ensure_ascii=False)
    print("\nwrote %s" % dest)


if __name__ == "__main__":
    main()
