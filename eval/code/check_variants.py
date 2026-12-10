#!/usr/bin/env python3
"""Check that plausible spellings of a correct answer still grade as correct.

The existing self-check asks one question: does the key grade itself? That
catches empty keys and typos in the key, and nothing else. It does not ask
whether a *correct* answer written slightly differently still passes, which is
the failure mode that actually costs points in a live run.

Two real examples from the published rounds:

  key "npm/"  -- an agent answering "npm" scored zero, because the tokenizer
                 kept the trailing slash. Cost about 2 pp across three arms.

  key "pnpm install" -- the question said to answer with the package manager
                 only, and an agent answering "pnpm" scored zero.

This script enumerates the shapes a correct short answer realistically takes and
reports every key where one of them fails. It does not decide what to do about a
hit: some are grader normalisation bugs, some are keys that carry a token the
question never asked for.

    python3 code/check_variants.py [--verbose]
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import grade  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETS = [
    ("主表", "data/answers.json"),
    ("真实文档轮", "data/real/answers.json"),
    ("真实文档轮 v2", "data/real2/answers.json"),
]


def variants(key):
    """Answer forms that a careful reader would call correct."""
    out = [
        ("原样", key),
        ("句末句号", key.rstrip(".") + "."),
        ("包在反引号里", "`%s`" % key),
        ("一句话里", "The answer is %s." % key),
        ("首字母大写", key[:1].upper() + key[1:]),
        ("前后空格", "  %s  " % key),
    ]
    # Only ask about the slash where the key itself is a path-like answer.
    # Adding a slash to "Go" or "CLA" tests nothing real, and reported eleven
    # false hits before this was narrowed.
    if key.endswith("/"):
        out.append(("去掉尾部斜杠", key.rstrip("/")))
    return out


def load(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return {}
    data = json.load(open(full))
    if isinstance(data, dict):
        out = {}
        for k, v in data.items():
            out[k] = v if isinstance(v, str) else v.get("answer", "")
        return out
    return {q.get("id"): (q.get("answer") or q.get("key") or "") for q in data}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()

    total = bad = 0
    problems = []
    for label, path in SETS:
        keys = load(path)
        if not keys:
            continue
        for qid, key in keys.items():
            if not key:
                continue
            total += 1
            for name, text in variants(key):
                if not grade(text, key):
                    bad += 1
                    problems.append((label, qid, key, name, text))
                    break

    print("检查 %d 个答案键，%d 个存在合理写法被判错的情况" % (total, bad))
    if problems:
        print()
        for label, qid, key, name, text in problems:
            print("[%s] %s" % (label, qid))
            print("    键: %r   被判错的写法(%s): %r" % (key, name, text))
        if not a.verbose:
            print("\n（加 --verbose 显示全部，当前已全部显示）")
    else:
        print("没有发现。")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
