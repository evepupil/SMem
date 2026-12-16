#!/usr/bin/env python3
"""How much does the documentation budget change the corpus?

The real-document round selects docs by a rule, not by a principle: walk the
tree, keep `.md/.mdx/.rst`, skip CHANGELOG, sort by path, and stop once a
repository's documents reach 300 KB. The 300 KB is a choice. This prints what
that choice costs -- how many documents enter or leave as the budget moves, and
which questions' repositories are affected.

It does not decide which budget is right. It makes the answer to "would a
different reasonable number have produced a different corpus?" a number instead
of a shrug.

    python3 code/corpus_sensitivity.py --root /path/to/repositories
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "brc", os.path.join(HERE, "build_real_corpus.py"))
brc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brc)

BUDGETS = [150, 200, 300, 450, 600]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True,
                    help="directory holding the repository snapshots")
    a = ap.parse_args()

    per_repo = {}
    for repo in brc.REPOS:
        root = os.path.join(a.root, repo)
        if not os.path.isdir(root):
            print("跳过 %s：目录不存在" % repo)
            continue
        docs = brc.collect_docs(root)
        per_repo[repo] = docs

    print("%-24s %s" % ("仓库", "  ".join("%6dKB" % b for b in BUDGETS)))
    for repo, docs in per_repo.items():
        counts = [len(brc.select_docs(docs, b * 1024)) for b in BUDGETS]
        print("%-24s %s" % (repo, "  ".join("%8d" % c for c in counts)))

    baseline = {repo: set(p for p, _ in brc.select_docs(docs, 300 * 1024))
                for repo, docs in per_repo.items()}

    print()
    print("%-10s %8s %8s %8s" % ("预算", "文档数", "新增", "移除"))
    for b in BUDGETS:
        total = added = removed = 0
        for repo, docs in per_repo.items():
            chosen = set(p for p, _ in brc.select_docs(docs, b * 1024))
            total += len(chosen)
            added += len(chosen - baseline[repo])
            removed += len(baseline[repo] - chosen)
        print("%-10s %8d %8d %8d" % ("%dKB" % b, total, added, removed))

    print()
    print("300KB 只是规则里的一个数。上表的差就是换一个同样合理的数字会换掉多少"
          "文档；文档换了，题目能不能在语料里找到答案也不再是同一件事。")


if __name__ == "__main__":
    sys.exit(main())
