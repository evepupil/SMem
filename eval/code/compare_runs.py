#!/usr/bin/env python3
"""Compare two runs of the same benchmark arm by arm.

Used to check that the interleaved rerun reproduces the earlier sequential run,
and to see whether sharing time-of-day drift across arms moved the control
baseline.

    compare_runs.py data/ data/interleaved/

Prints, per arm: accuracy in both runs, the difference, a paired McNemar test on
the questions both runs answered, and the timeout counts.
"""

import json
import os
import sys
from math import comb


def load(path):
    rows = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            rows[r["id"]] = r
    return rows


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def wilson(k, n, z=1.96):
    import math
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * max(0.0, c - h), 100 * min(1.0, c + h))


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: compare_runs.py <run_a_dir> <run_b_dir>")
    a_dir, b_dir = sys.argv[1], sys.argv[2]
    answers = json.load(open(os.path.join(os.path.dirname(__file__), "..",
                                          "data", "answers.json")))
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "g", os.path.join(os.path.dirname(__file__), "grade_v5.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)

    def correct(r):
        if r["rc"] != 0:
            return False
        key = answers[r["fid"]]["answer"]
        return bool(g.grade(r["answer"], key) or g.eq_ok(r["answer"], key))

    arms = sorted(f[:-6] for f in os.listdir(a_dir)
                  if f.endswith(".jsonl") and not f.startswith("h_void"))
    print("%-14s %8s %8s %8s %10s %s" %
          ("arm", "run_a", "run_b", "delta", "McNemar p", "timeouts a/b"))
    for arm in arms:
        pa = os.path.join(a_dir, arm + ".jsonl")
        pb = os.path.join(b_dir, arm + ".jsonl")
        if not (os.path.exists(pa) and os.path.exists(pb)):
            continue
        A, B = load(pa), load(pb)
        ka = sum(1 for r in A.values() if correct(r))
        kb = sum(1 for r in B.values() if correct(r))
        shared = set(A) & set(B)
        only_a = sum(1 for i in shared if correct(A[i]) and not correct(B[i]))
        only_b = sum(1 for i in shared if not correct(A[i]) and correct(B[i]))
        ta = sum(1 for r in A.values() if r["rc"] != 0)
        tb = sum(1 for r in B.values() if r["rc"] != 0)
        print("%-14s %7.1f%% %7.1f%% %+7.1f %10.2g %d/%d" %
              (arm, 100 * ka / len(A), 100 * kb / len(B),
               100 * kb / len(B) - 100 * ka / len(A),
               mcnemar(only_a, only_b), ta, tb))
    print()
    print("A = %s\nB = %s" % (a_dir, b_dir))


if __name__ == "__main__":
    main()
