#!/usr/bin/env python3
"""Say, for every published artifact, which script made it and from what.

The repository ships raw records plus scripts, so every number is recomputable.
But "recomputable" is not the same as "traceable": a reader holding stats.json
cannot tell which of the six analysis scripts wrote it, nor which of the several
thousand records went in. This writes that mapping out, with a digest over each
input set, so a diff in any input changes the line and the mismatch is visible.

Regenerate after changing data or scripts:

    python3 code/gen_provenance.py

`verify.sh` regenerates it and fails if the committed copy differs.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def digest(paths):
    """One digest over a set of inputs: sorted (relative path, content)."""
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(os.path.relpath(p, ROOT).encode())
        h.update(b"\0")
        h.update(open(p, "rb").read())
        h.update(b"\0")
    return h.hexdigest()[:16]


def expand(pats):
    out = []
    for pat in pats:
        if isinstance(pat, str) and pat.endswith("/"):
            base = os.path.join(ROOT, pat.rstrip("/"))
            for dp, _, fs in os.walk(base):
                for f in sorted(fs):
                    out.append(os.path.join(dp, f))
        elif "*" in pat:
            import glob
            # A glob can land on a directory (rep1, rep2 ...). Expand those to
            # the files underneath; only files take part in the digest.
            for hit in glob.glob(os.path.join(ROOT, pat)):
                if os.path.isdir(hit):
                    for dp, _, fs in os.walk(hit):
                        for f in sorted(fs):
                            out.append(os.path.join(dp, f))
                else:
                    out.append(hit)
        else:
            p = os.path.join(ROOT, pat)
            if os.path.isfile(p):
                out.append(p)
    return sorted(set(x for x in out if os.path.isfile(x)))


# (artifact, producing script, input patterns)
ARTIFACTS = [
    ("stats.json", "code/analyze.py",
     ["data/*.jsonl", "data/agents/*.jsonl", "data/questions.json",
      "data/answers.json", "data/repos.json"]),
    ("data/scale/stats.json", "code/analyze_scale.py",
     ["data/scale/rep*", "data/scale/*.jsonl", "data/scale/questions.json"]),
    ("data/real2/stats.json", "code/analyze_real2.py",
     ["data/real2/rep*", "data/real2/retry_out/", "data/real2/questions.json",
      "data/real2/answers.json"]),
    # The three later rounds reuse the same analyser on a different corpus. They
    # are listed separately because each published number has to be traceable to
    # the rows it came from, including the retry rows that replace the runs a
    # gateway error killed.
    ("data/big/stats.json", "code/analyze_real2.py",
     ["data/big/rep*", "data/big/retry_out/", "data/big/questions.json",
      "data/big/answers.json"]),
    ("data/shuf/stats.json", "code/analyze_real2.py",
     ["data/shuf/rep*", "data/shuf/retry_out/", "data/shuf/questions.json",
      "data/shuf/answers.json"]),
    ("data/real_x/stats.json", "code/analyze_real2.py",
     ["data/real_x/rep*", "data/real_x/retry_out/", "data/real_x/questions.json",
      "data/real_x/answers.json"]),
    ("report.html", "gen_report.py",
     ["stats.json", "data/repos.json", "data/answers.json"]),
    ("data/model_pro/MANIFEST.sha256", "code/analyze_model_pro.py",
     ["data/model_pro/*.jsonl", "data/model_pro/ids.txt"]),
]


def main():
    lines = [
        "# 产物出处",
        "",
        "每一个公布的数字都能追到这里：哪个脚本生成、读了哪些文件、那批文件的摘要。",
        "摘要变了而产物没变，说明有数据没进生成流程；产物变了而摘要没变，说明脚本被人改过。",
        "",
        "由 `code/gen_provenance.py` 生成，`verify.sh` 会重算并比对，手改无效。",
        "",
        "| 产物 | 生成脚本 | 输入 | 文件数 | 输入摘要 | 产物摘要 |",
        "|---|---|---|---|---|---|",
    ]
    for art, script, pats in ARTIFACTS:
        apath = os.path.join(ROOT, art)
        inputs = expand(pats)
        adig = (hashlib.sha256(open(apath, "rb").read()).hexdigest()[:16]
                if os.path.exists(apath) else "缺失")
        lines.append("| `%s` | `%s` | %s | %d | `%s` | `%s` |"
                     % (art, script, "、".join("`%s`" % p for p in pats),
                        len(inputs), digest(inputs) if inputs else "无", adig))
    lines += [
        "",
        "## 两级复现",
        "",
        "**一级：不要模型，只重算。** `./verify.sh` 从仓库内的原始记录重跑所有统计，",
        "重生成报告，逐字节比对，并校验全部清单。它不需要联网、不需要密钥、不需要",
        "仓库快照，几秒内跑完。任何人对任何一个数字有疑问，跑它即可。",
        "",
        "**二级：真的重跑。** 需要 docker、一个 Anthropic 兼容网关和密钥。",
        "`docs/reproduce.md` 给了完整命令。这一级复现的是方法，不一定复现出同样的",
        "小数位——模型不是确定性的，服务端也会变。",
        "",
    ]
    out = os.path.join(ROOT, "data", "PROVENANCE.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("wrote %s" % os.path.relpath(out, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
