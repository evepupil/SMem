#!/usr/bin/env python3
"""How does plain text search scale, versus an indexed lookup?

The end-to-end rounds only reach 1271 documents (~11 MB) because that is all the
real documentation the snapshots contain. At that size grep is still cheap, so
the experiment cannot answer "does grep fall over at 100k documents".

What it can do is measure the *mechanism*: how the cost of a grep scan grows
with corpus size, next to how the memory CLI's cost grows. That is a systems
measurement, needs no model, and is reproducible in seconds.

This script replicates the shipped corpus N times, then for each scale reports

    bytes scanned      what a full-text scan has to read
    grep cold/warm    wall time of `grep -rl <term>` over the replica tree
    mem search        wall time of the memory CLI's indexed lookup
    bytes returned    size of what grep hands back (the part that lands in a
                      model's context; an index returns matching snippets)

Caveat stated in the output: this measures mechanism, not accuracy. The
extrapolation to 100k documents is an extrapolation.

    python3 code/scale_cost.py [--scales 1,10,100] [--mem path/to/mem]
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_STORE = os.path.join(ROOT, "data", "shuf")


def find_store():
    """The shipped corpus lives next to the round that used it."""
    # Pick the first round that actually ships a corpus directory.
    for cand in ("data/big", "data/shuf", "data/real2"):
        p = os.path.join(ROOT, cand)
        if os.path.isdir(os.path.join(p, "corpus")):
            return p
    return DEFAULT_STORE


def replicate(src_docs, factor, dest):
    """Copy the corpus `factor` times into dest with distinct paths."""
    os.makedirs(dest, exist_ok=True)
    n = 0
    for k in range(factor):
        for dp, _, files in os.walk(src_docs):
            rel = os.path.relpath(dp, src_docs)
            out_dir = os.path.join(dest, "c%03d" % k, rel)
            os.makedirs(out_dir, exist_ok=True)
            for f in files:
                if not f.endswith(".md"):
                    continue
                shutil.copyfile(os.path.join(dp, f), os.path.join(out_dir, f))
                n += 1
    return n


def timeit(fn, repeat=3):
    best = None
    for _ in range(repeat):
        t0 = time.time()
        out = fn()
        dt = time.time() - t0
        best = dt if best is None else min(best, dt)
    return best, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scales", default="1,10,100")
    ap.add_argument("--mem", default=os.environ.get("MEM", ""))
    ap.add_argument("--term", default="release")
    ap.add_argument("--store", default="",
                    help="round directory holding the corpus; default: auto")
    a = ap.parse_args()

    store = a.store or find_store()
    docs = os.path.join(store, "corpus")
    if not os.path.isdir(docs):
        # The rounds keep documents under store/projects/<repo>/*.md
        docs = os.path.join(store, "store")
    if not os.path.isdir(docs) and store.endswith("real2"):
        docs = os.path.join(store, "corpus")
    if not os.path.isdir(docs):
        raise SystemExit("no corpus under %s" % store)

    n_docs = sum(1 for dp, _, fs in os.walk(docs) for f in fs if f.endswith(".md"))
    total_bytes = sum(os.path.getsize(os.path.join(dp, f))
                      for dp, _, fs in os.walk(docs) for f in fs if f.endswith(".md"))
    print("基准语料: %d 篇, %.1f MB" % (n_docs, total_bytes / 1e6))
    print()
    print("%-8s %10s %10s %12s %12s %12s" % (
        "倍数", "文档数", "语料MB", "grep 秒", "命中字节", "mem search 秒"))
    rows = []

    for factor in [int(x) for x in a.scales.split(",")]:
        tmp = tempfile.mkdtemp(prefix="scalecost_")
        try:
            n = replicate(docs, factor, os.path.join(tmp, "projects"))
            mb = sum(os.path.getsize(os.path.join(dp, f))
                     for dp, _, fs in os.walk(os.path.join(tmp, "projects"))
                     for f in fs if f.endswith(".md")) / 1e6

            def scan():
                r = subprocess.run(
                    ["grep", "-rl", a.term, os.path.join(tmp, "projects")],
                    capture_output=True, text=True)
                hits = [x for x in r.stdout.split("\n") if x]
                size = sum(os.path.getsize(h) for h in hits)
                return size

            gsec, hit_bytes = timeit(scan)

            msec = "-"
            if a.mem and os.path.exists(a.mem):
                env = dict(os.environ, SMEM_HOME=tmp,
                           XDG_DATA_HOME=os.path.join(tmp, ".local"))
                subprocess.run([a.mem, "index"], capture_output=True, env=env)
                msec = "%.2f" % timeit(lambda: subprocess.run(
                    [a.mem, "search", a.term], capture_output=True, env=env))[0]

            print("%-8d %10d %10.1f %12.2f %12.1f %12s" % (
                factor, n, mb, gsec, hit_bytes / 1e6, msec))
            rows.append({"factor": factor, "docs": n, "mb": round(mb, 1),
                         "grep_s": round(gsec, 2),
                         "hit_mb": round(hit_bytes / 1e6, 1), "mem_s": msec})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # 报告的表格从这份 JSON 读，不从散文里抄。
    out = os.path.join(ROOT, "data", "scale_cost.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote %s" % out)
    print()
    print("读数说明：grep 列是「扫一遍全部文档」的墙钟，随语料线性增长；")
    print("命中字节是它交给模型的内容量，同样随语料增长（因为命中数变多）。")
    print("mem search 列是索引查询，与语料规模基本无关。")
    print("这是机制测量，不是准确率测量；十万级的端到端没做，外推要标明。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
