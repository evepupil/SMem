# 大语料轮（每仓库 2 MB 预算）

同一个 42 题、同一个 harness、同一套判分，只把语料预算从 300 KB 提到 2 MB。
用来回答：当文档总量装不进上下文窗口时，「按需检索」和「全塞进 AGENTS.md」
还是不是一回事。

- 语料 1271 篇（`DOC_BUDGET_KB=2000` 重建）
- facebook 的 `AGENTS.md` 2.1 MB，约 53 万 token
- 3 轮 × 3 臂 × 42 题

生成：`python3 code/analyze_real2.py --data data/big`
运行：`code/run_big_corpus.sh <work-dir> 3`
