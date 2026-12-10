# 复现指南、材料清单与成本

章节号与主 README 的导航表一致。本文件是 §8、§9、§10 的全文（含 8.5、8.6 两个小节）。

## 8. 复现

复现分两级，别混着说。

**一级：只重算，不跑模型。** 仓库里带着每一轮的原始记录，`./verify.sh` 从这些记录重跑全部
统计、重生成报告、校验全部清单，并核对文档里引用的数字。不需要联网、不需要密钥、不需要
仓库快照，几秒跑完。任何人对任何一个数字有疑问，跑它。**这是"数字可复现"的全部含义。**

**二级：真的重新跑一遍。** 需要 docker、一个 Anthropic 兼容网关和密钥，时间从数小时起。
这一级复现的是**方法和方向**，不是同样的小数位——模型本身不确定，服务端也会变。声称
二级能复现出一模一样的 99.2% 是不诚实的，本文档不做这个承诺。

每个产物由哪个脚本生成、读了哪些文件，见 `data/PROVENANCE.md`（由 `code/gen_provenance.py`
生成，`verify.sh` 重算比对，手改无效）。

```
README.md
report.html       可视化报告（自包含，样式内联；字体走 Google Fonts，取不到时回落系统字体）
stats.json        全部统计量（由 analyze.py 生成）
repos.json        28 个仓库的文件数/内容摘要
corpus/           记忆语料：402 个文件，其中 341 条笔记（+29 个 MEMORY.md 索引）是实验的自变量（见 corpus/README.md）
code/
  analyze.py      独立复算：只读包内文件即可复现全部数字
  run_v5.py       执行器（含加固：绑定校验、泄漏扫描、审计封存、私有 tmp）
  grade_v5.py     判分器（复用 analyze.py 的单一实现，带 --selftest）
  phase_sub.sh    阶段控制：清场、重建空库、绑定 store、并发分片
  phase3.sh       早期版本（未加固，仅存档）
  guard/          评测机上的防护脚本与说明
data/
  questions.json  150 道题
  answers.json    答案键
  *.jsonl         容器正式数据（顺序调度）：6 个臂各 150 条
  retry_dsh_none.jsonl   dsh 对照组 13 条故障补跑（未覆盖原数据）
  agents/         第三个条件（AGENTS.md 臂）：3 个 harness 各 150 条
  scale/          规模实验：3 臂各 150 条
  real/           真实文档实验早期版（24 题、n=22，已被 real2 取代）
  real2/          真实文档实验：6 轮 × 4 臂 × 42 题（含 grep 臂）
  real_x/         同一份 144 篇语料，换 harness：dsh 3 臂、codex 3 臂，各 3 轮
  shuf/           1271 篇打散语料：4 臂 × 3 轮，另有 dsh 的 grep 臂 3 轮
  big/            1271 篇顺序语料：3 臂 × 3 轮
  */retry_out/    基础设施故障的补跑结果（对称规则，见 code/retry_failed.sh）
  host_v1/        宿主机时代的归档数据（不参与结论，仅说明为何改用容器）：
                    *.jsonl              加固后顺序轮
                    interleaved/         按块交错轮（真正的交错数据在这里）
                    run1/                加固前第一轮
                    legacy_replicates/   第一轮的重复测量
  void/           作废记录 + 原因说明
  MANIFEST.sha256 校验

> 容器轮本身**就是按块交错的**（`docker/chain_blocks.sh`：块在外层、臂在内层，
> 9 块 × 6 臂），所以没有、也不需要单独的容器版交错数据。曾经放在 `data/interleaved/`
> 的六个文件其实是 `data/*.jsonl` 的逐字节副本，已从包内移除，避免被当成第二轮数据。
```

校验包完整性（**在包根执行**，两份清单各管一片）：

```sh
shasum -a 256 -c data/MANIFEST.sha256    # 脚本、配置、文档、容器脚本与代表性原始记录，期望 204 项全部 OK
shasum -a 256 -c corpus/MANIFEST.sha256  # 记忆语料，期望 372 项全部 OK
```

`corpus/MANIFEST.sha256` 覆盖语料目录下除运行时 `.smem.lock` 与清单自身以外的全部文件
（402 个文件里 29 个锁文件是 SMem 跑起来才生成的，不进清单）。
`data/MANIFEST.sha256` 不是“全部追踪文件”的镜像，而是挑过的：脚本、配置、文档、
容器脚本、代表性原始记录和统计都在里面；`data/big/`、`data/shuf/`、`data/model_pro/`
与两份真实文档语料各自另有 `MANIFEST.sha256`，`verify.sh` 第 4 步会一并校验。
增删文件后要重新生成对应清单，否则校验会悄悄漏掉内容。

复算全部统计：

```sh
python3 code/analyze.py
# 输出应为 93.3 / 98.0 / 97.3 vs 12.7 / 12.0 / 12.7（全量口径）
# 报告主表用的是 stats.json 的 clean 字段（147 题）：93.2 / 98.0 / 97.3 vs 11.6 / 10.9 / 11.6

python3 code/analyze_real2.py
# 真实文档轮：41 道有效题 × 6 轮 × 4 臂
# 输出应为 smem 99.2 / agents 100.0 / grep 99.6 / none 82.5

python3 code/analyze_real2.py --data data/real_x
# 同一份语料的另外两个 harness：dsh 99.2 / 99.2 / 72.4，codex 98.4 / 100.0 / 48.8

python3 code/analyze_real2.py --data data/shuf
python3 code/analyze_real2.py --data data/big
# 1271 篇语料上两种排布：打散轮 100 / 100 / 99.2 / 82.1，顺序轮 100 / 100 / 85.4

python3 code/scale_cost.py --store data/real2 --scales 1,10,50
# 规模成本斜率（需要 Linux 上的 mem 二进制；macOS 上会报 Exec format error）

python3 code/probe_tail.py --build /tmp/probe
# 造出 307 KB 的 AGENTS.md（末尾埋 TAILMARK-7742），用来验证某个 harness 到底
# 读到了全文还是只读到前面一截。判定见 docs/experiments.md §2.13

python3 code/check_data.py
# 数据自检：答案键自洽、无空键、无重复 id、已修缺陷不复发（216 道题）

python3 gen_report.py
# 重新生成 report.html；与仓库内版本应逐字节一致
```

一条命令跑完上面全部（含两份清单校验与逐字节比对）：

```sh
./verify.sh
```

**执行器路径可覆盖**：`run_v5.py` 的主要路径改由环境变量驱动（默认值仍是评测机路径，需按下表覆盖）：

```sh
export SMEM_EVAL_BASE=/your/bench        # 题库与仓库快照根目录
export SMEM_EVAL_STORE=/your/store       # 有记忆臂的库
export SMEM_EVAL_EMPTY=/your/empty       # 无记忆臂的空库
export SMEM_EVAL_AUDIT=/your/audit       # 审计输出（agent 不可读）
export SMEM_EVAL_SECRET=/your/secret     # 答案键目录
export SMEM_EVAL_ISO=/usr/local/bin/iso-run
printf "%s\n" <question-id> > ids.txt
python3 code/run_v5.py --h claude --cond smem --ids-file ids.txt --out out.jsonl
```

**复现等级**：

| 层级 | 状态 |
|---|---|
| 统计层（原始记录 → 全部数字） | **完全可复现**，无需外部依赖 |
| 语料层（笔记内容） | **已提供**，见 `corpus/` |
| 执行层（主实验 1350 次 + 附加实验 1422 次） | **不可完整复现**：脚本、二进制、配置齐全，但缺两样外部依赖（见下） |
| 审计层（隔离**规则**可复核） | 扫描器、隔离脚本、仓库校验脚本均已提供；但**转录原件与仓库清单未随包**，因此"零泄漏"只能复核规则，不能复核结论 |

执行层缺什么，逐项说明：

| 缺失项 | 影响 | 已知信息 |
|---|---|---|
| 28 个仓库快照 | 无法还原题目语境 | `repos.json` 给出 URL 与内容摘要；其中 **6 个**附带 git commit SHA（`ai/nanoid`、`date-fns`、`hashicorp/terraform`、`moment`、`tiangolo/typer`、`tj/commander.js`），其余 22 个是目录拷贝，无 git 元数据 |
| 仓库 git 元数据 | 无法按 commit 重建当时的树 | 28 个仓库里只有 **6 个**留有 commit SHA，其余是目录拷贝 |

`smem` 二进制（`bin/mem`）与三个 harness 配置（`cfg/`，已脱敏）都随包，不构成缺口。

**注意**：本包的 `run_v5.py` 默认路径指向评测机（`/home/agent/bench`、`$HOME/bench/audit` 等），需按第 8 节的环境变量表逐项覆盖才能在他处运行。

### 发布版本冻结

本包已纳入 git。发布快照 `v1.0-eval` 之后，数据上加了 dsh 与 codex 两个 harness 的轮次、1271 篇语料的 grep 臂与全部补跑记录，代码上加了 `code/retry_failed.sh`、`code/probe_tail.py`、`code/scale_cost.py` 与 `code/grader_sensitivity.py`。冻结时 `git ls-files` 为 837；这个数会随提交变化，核对以命令输出为准。

```bash
git describe --tags        # 形如 v1.0-eval-95-g9961190（标签之后仍有提交）
git rev-parse v1.0-eval^{commit}   # 53f7cc29317abb3f059ab8afe7c6cc01ec891859
git ls-files | wc -l       # 837，随提交变化
```

`git status --short` 应为空。若不为空，说明包在冻结后被改动，两份 MANIFEST 都需要重新生成。

### 8.4 容器化（推荐用于重跑与复核）

宿主机版为了隔离用了 uid、sudoers、mount namespace 和 nftables。这些能隔离也能
闯祸——调试时把沙箱内层脚本单独拿出来以 root 跑过一次，四层 tmpfs 落到宿主机，
把 `/run` 盖掉，sshd 与 docker 失联 17 小时。

容器版把隔离换成更简单的东西：一个用户、一个文件系统、一个网络命名空间。
"记忆臂不能读存储"不再靠权限链，而是靠**不挂载**它。

```bash
docker build -f docker/Dockerfile -t smem-eval:1.0 .
./docker/run_arm.sh claude smem --all
./docker/run_arm.sh claude none --all
```

| 条件 | `/store` | 仓库树 | 后果 |
|---|---|---|---|
| `smem` | 真实库（340 条笔记） | `repos` | 能读记忆 |
| `none` | 空库（0 条笔记） | `repos` | 工具可用但查不到东西 |
| `agents` | 空库（0 条笔记） | `repos_agents`（含 `AGENTS.md`） | 记忆来自自动加载的文件 |

三个条件都挂 `/eval/bin/mem` 且都挂一个库，只有记忆臂那个库里有笔记。这与已发布用法一致：对照组的工具要「能用但返回空」，而不是「崩溃」——两种失败方式对模型行为的影响不同。

开跑前会断言这个前提，不满足就拒绝启动：

```
ABORT: cond=smem but /store holds no notes (0 .md files)
ABORT: cond=none but /store holds 340 notes; refusing to run
ABORT: cond=agents but <dir> has no instruction file
```

**§2 里标为「容器」的表都是容器版结果**（2026-12-02 21:23 起跑，05:36 结束，1350 次全部在容器内完成）；标为「宿主机时代」的两节属 `data/host_v1/`，不要与容器表相减。。宿主机版数据归档在 `data/host_v1/`，供对照。

## 8.5 复现材料清单

| 材料 | 状态 | 位置 |
|---|---|---|
| 语料（341 条笔记） | 全量 | `corpus/` |
| 题库与答案键 | 全量 | `data/questions.json`、`data/answers.json` |
| 全部 1350 条结果 | 全量 | `data/`、`data/agents/`（每个臂 150 行） |
| dsh 故障补跑 13 条 | 附上，未覆盖原数据 | `data/retry_dsh_none.jsonl`（见 §2.5） |
| 规模实验 450 条 | 全量 | `data/scale/` |
| 真实文档六轮 756 条 | 全量 | `data/real2/rep1..rep6/` |
| 判分器 | 单一实现 | `code/analyze.py` + `code/grade_v5.py` |
| 容器（执行层） | 完整 | `docker/` |
| **smem 二进制 v2.0.0** | 附上 | `bin/mem`（5.5 MB，linux-amd64） |
| **三个 harness 配置** | 附上（已脱敏） | `cfg/` |
| 仓库快照 | 部分 | 28/28 有内容摘要，6/28 有 commit |
| 仓库 commit 全集 | 无法提供 | 快照的 `.git` 里 refs 已被剥离，原始克隆也已删除 |
| 过程审计 | 已附 | `evidence/process_audit.md`（对照全局标准的自检与整改） |
| 清理助手 | 已附 | `scripts/safe_rm.sh`（默认 dry-run，解析真实路径，需确认目标数） |

关于最后一行：仓库快照保留了 `.git` 目录，但 `refs/heads` 和 `packed-refs` 为空，
`git rev-parse HEAD` 无法解析——建快照时把历史剥掉了。要补齐只能重新克隆，而上游
已经前移，拿不回同一时刻的树。所以 `repos.json` 里给的是**内容摘要**（文件数、字节数、
digest，28/28 覆盖），它足以校验"你手上的树是不是当时那棵"，但不足以重建。

诚实结论：**执行层与判分可以用本包完整复现，仓库树的字节级复现只对有 commit 的 6 个成立。**


### 8.6 两组附加实验怎么重建

```bash
# 规模实验（1200 条/仓库）
python3 code/gen_scale_corpus.py --out corpus_scale --per-repo 1200
python3 code/gen_agents_md.py --corpus corpus_scale --out agents_scale

# 真实文档实验（注意：必须从工作树里剥掉文档，否则对照组能直接读到）
python3 code/build_real_corpus.py --store <store> --docs <realdocs> --out store_real
# 然后对每个题目仓库，在仓库树里删除对应文档文件（本实验删了 72 个）
```

`build_real_corpus.py` 会用真实文档替换反写笔记，并生成对应的 `AGENTS.md` / `CLAUDE.md`。
剥文档这一步刻意没有写进脚本：它是实验条件的一部分，而不是构建步骤，写进脚本容易被忘掉。

跑完要清理这些中间产物时，用 `scripts/safe_rm.sh`，不要直接 `rm -rf`：

```bash
scripts/safe_rm.sh --root $HOME/bench --target store_real2 --target thin_nodocs2
# 先 dry run 看清单和大小；确认后按提示加 --confirm <数量>
```

## 9. 成本

### 9.1 墙钟时间

| 项目 | 值 |
|---|---|
| 起跑 | 2026-12-02 21:23:08 |
| 结束 | 2026-12-03 05:36:40 |
| **总耗时** | **8 小时 13 分** |
| 规模 | 90 个臂块（9 臂 × 10 块），1350 次问答 |
| 平均 | 22 秒 / 次 |
| 单块耗时 | 40–65 分钟（对照组集中时最长） |
| 开跑前自检 | 约 65 分钟（含框架审计、codex 评审、六项金丝雀） |

九个臂按块并发，所以墙钟由该块最慢的臂决定——三个臂的每块墙钟中位分别是 124.8 / 47.5 / 167.6 秒，由最慢的对照组决定。

### 9.2 token 消耗

**本轮结果文件里没有记录 token**（当时的执行器只存答案与耗时）。以下是事后实测的单题样本与推算，标注口径：

| harness | 条件 | 实测单题 | 150 题推算 |
|---|---|---|---|
| claude | smem | 72.3k | 10.9M |
| claude | none | 141k–147k | 21.5M |
| claude | agents | 12.7k | 1.9M |
| codex | smem | 28.4k | 4.3M |
| codex | none | 50.9k | 7.6M |
| codex | agents | ~10k（估） | 1.5M |
| dsh | 三条件 | **未测**（不输出用量） | 8–16M（按同量级估） |
| | | **合计（不含 dsh）** | **约 47.7M** |

含 dsh 的估算区间是 **约 56–64M**（47.7M 加 dsh 的 8–16M）；若考虑对照组的长尾（宿主机版曾出现单题 1,147 万 token 的探索），上界可能到 150M。本轮超时数明显少于宿主机轮（0/6/35 对 54/29/56），长尾应更短，因此更接近下界。

**为什么无法精确**：claude/codex 的用量在子进程输出里，执行器只截取了答案；dsh 根本不打印用量；网关（new-api）的记账接口需要管理员凭据，手头只有普通 API key。

**已修并验证**：执行器现在把用量写进结果行的 `tok` 字段（claude 取 JSON 的 `usage` 四项之和，codex 解析 `tokens used`；dsh 不提供）。实测确认：

```
claude smem 单题 → tok=72274
codex  smem 单题 → tok=21006
```

dsh 若不输出用量，该字段为 `null`——不猜、不填假值。下次重跑本节可换成实测合计。

## 10. 环境

- 评测机：Linux 6.8，24 核 / 31 GB，harness 以非特权用户 `agent` 运行
- 记忆库由独立用户 `memstore` 持有，权限 `0700`
- 网关：OpenAI 兼容端点，经本地代理转发
- 版本：Claude Code 2.1.331、codex-cli 0.172.0、dsh 0.2.2-rc.5、Node v22.23.5、Python 3.11.2（`docker run --rm --entrypoint sh smem-eval:1.0 -lc 'claude --version; node -v'` 可复核）
- 模型统一 `deepseek-v4.1-flash`
