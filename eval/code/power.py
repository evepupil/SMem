#!/usr/bin/env python3
"""What can this design actually detect?

The documents say things like "41 items only detect effects above about 10
points". That was an estimate. This computes it.

For a paired design the quantity that matters is not the number of items but the
number of **discordant** pairs: items where the two arms disagree. Items both
arms get right, or both get wrong, carry no information about the difference.
With 41 items and arms near the ceiling, few items disagree, and the design is
weak no matter how many items there are.

The exact McNemar test is a binomial test on the discordant pairs, so power is
computed by enumerating the binomial, not by a normal approximation:

    power(D, p) = P(reject | D discordant pairs, A wins each with prob p)
    MDE         = smallest accuracy gap detectable at the given power

    python3 code/power.py data/real2/stats.json ...
"""

import json
import math
import sys


def binom_pmf(n, k, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def reject_region(n, alpha=0.05):
    """Two-sided exact McNemar: which counts of A-wins are rejected."""
    ks = []
    for k in range(n + 1):
        p = min(1.0, 2 * sum(binom_pmf(n, i, 0.5) for i in range(0, min(k, n - k) + 1)))
        if p < alpha:
            ks.append(k)
    return set(ks)


def power(n, p, alpha=0.05):
    if n == 0:
        return 0.0
    return sum(binom_pmf(n, k, p) for k in reject_region(n, alpha))


def min_p(n):
    """Smallest p-value the exact test can ever produce with n discordant pairs."""
    best = 1.0
    for k in range(n + 1):
        best = min(best, min(1.0, 2 * sum(binom_pmf(n, i, 0.5)
                                          for i in range(0, min(k, n - k) + 1))))
    return best


def mde(n, target=0.8, alpha=0.05):
    """Smallest win-rate p above 0.5 that reaches `target` power."""
    p = 0.5
    while p < 1.0:
        if power(n, p, alpha) >= target:
            return p
        p += 0.001
    return None


def report(path):
    st = json.load(open(path))
    items = None
    for arm, per_rep in st.get("acc", {}).items():
        items = len(per_rep)
        break
    # The analyser stores results per rep; recompute discordant counts from the
    # stored majority verdict instead, which is what the claims rest on.
    pairs = st.get("paired_majority", {})
    print("== %s" % path)
    if not pairs:
        print("  no paired results")
        return
    for name, (b, c, p) in pairs.items():
        d = b + c
        if d == 0:
            print("  %-24s 不一致 0 对：这个设计对它没有分辨力，无论题量多少" % name)
            continue
        target = mde(d)
        if target is None:
            if not reject_region(d):
                print("  %-24s 不一致 %d 对：精确检验的最小可达 p 值是 %.3f，"
                      "**无论结果如何都不可能显著** —— 这里的 p 值没有意义"
                      % (name, d, min_p(d)))
            else:
                print("  %-24s 不一致 %d 对，实测 p=%.4f；最大功效 %.2f，"
                      "达不到 80%% —— 不显著不能读成「没有差别」"
                      % (name, d, p, power(d, 1.0)))
        else:
            print("  %-24s 不一致 %d 对，实测 p=%.4f；80%% 功效要求胜率 >= %.3f"
                  % (name, d, p, target))
    print()


def main():
    paths = sys.argv[1:] or ["data/real2/stats.json", "data/real_x/stats.json",
                             "data/shuf/stats.json", "data/big/stats.json"]
    print("配对设计的功效：决定分辨力的是**不一致对**的数量，不是题量。")
    print("题量 41 时，两个臂都答对或都答错的题不提供任何关于差异的信息。\n")
    for p in paths:
        try:
            report(p)
        except FileNotFoundError:
            print("跳过（不存在）: %s" % p)

    print("参考：题量 41 时，若两个臂完全互补（每题必有一个对），不一致对最多 41，")
    print("这时 80% 功效能检出的胜率约见下；若两个臂都接近满分，不一致对只有几对，")
    print("分辨力按平方根衰减。")
    for d in (2, 4, 6, 7, 10, 20, 41):
        t = mde(d)
        if t is None:
            if not reject_region(d):
                print("  不一致 %2d 对 -> 最小可达 p 值 %.3f，不可能显著" % (d, min_p(d)))
            else:
                print("  不一致 %2d 对 -> 最大功效 %.2f，达不到 80%%，无法给出可检出差距"
                      % (d, power(d, 1.0)))
        else:
            gap = (2 * t - 1) * d / 41 * 100
            print("  不一致 %2d 对 -> 80%% 功效下可检出的准确率差距约 %.0f pp" % (d, gap))


if __name__ == "__main__":
    main()
