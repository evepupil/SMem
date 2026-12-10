# 第二轮评审：第三个条件（纯 `AGENTS.md` 臂）统计复核

> 评审对象：`$HOME/Documents/New project/smem-eval`
> 评审快照（2026-12-01 读取，所有引用以此为准）：
>
> | 文件 | sha256 前 12 位 |
> |---|---|
> | `README.md` | `dfee944fef23` |
> | `stats.json` | `d9b763ad19ba` |
> | `code/analyze.py` | `6a0878393ac1` |
> | `code/gen_agents_md.py` | `8b58388f0850` |
> | `code/agents_chain.sh` | `927a5b2613eb` |
> | `code/run_v5.py` | `bfa34a171c44` |
> | `gen_report.py` | `47839aff9dd1` |
> | `report.html` | `89828e20a38c` |
> | `data/agents/claude_agents.jsonl` | `af8e6a24da9c` |
> | `data/agents/codex_agents.jsonl` | `88e3d93573ad` |
> | `data/agents/dsh_agents.jsonl` | `05fc830dd985` |
> | `data/MANIFEST.sha256` | `55d8fe3c89a4` |
>
> 复算方式：把整包复制到 `/tmp/smem-check/pkg`，在副本里跑 `python3 code/analyze.py`；另用独立脚本重写 `clean/toks/grade/eq_ok/wilson/mcnemar` 复算。**包内文件我没有改；本报告是我唯一写出的文件。**（评审期间 `review/` 与 `code/guard/` 下另有并发写入——`review/round2_v3_security.md`、`code/guard/iso-run.v3.sh`、`code/guard/setup-arms.sh` 的改动不是本次评审产生的；本报告的快照哈希只针对上表文件。）

**判定：request changes。** 数值层完全可复算（`145/147 = 98.6%`，McNemar 正确，`stats.json` 逐字节一致）；但「与 SMem 打平」的结论和「全局 5 题已修」的声明，按包内证据不能成立或不能复核。主结论「增益主要来自笔记可读」不受影响，受影响的是「纯文本文件与 SMem 等效」这一强表述。

---

## 一、可复算项（逐位核对通过）

1. **数据完整性**：`data/agents/*.jsonl` 各 150 行、150 个唯一 id，无重复/缺题；每个 id 的 `fid/repo/lang/cat` 与同一 harness 的 `smem`/`none` 臂**零不一致**。`data/MANIFEST.sha256` 共 59 条；我在快照上跑 `shasum -a 256 -c` 时 59/59 OK（含 3 个 agents 文件）。评审期间并发进程改了 `code/guard/iso-run.v3.sh` 与 `code/guard/setup-arms.sh`，故**现在**重跑清单会在这两个 guard 文件上 FAILED；`data/agents/*.jsonl`、`data/answers.json`、`data/questions.json` 仍与清单一致。
2. **同题**：三个 agents 臂与对应 harness 的 smem/none 臂是同一批 150 个 id；每个 15 题块的集合与 `questions.json` 对应块逐一相等。
3. **同序（需加限定）**：agents 的序列化顺序与 `data/interleaved/<h>_smem.jsonl` **逐行完全相同**（三个 harness 都是），但与主轮 `data/<h>_smem.jsonl` 不同（主轮是 25 题一批、agents 是 15 题一块 × 10 分片）。逐题配对按 `id` 做，故顺序差异不影响 McNemar；但「与 smem/none 臂同序」这句对**主轮**不成立，见 M1。
4. **污染题剔除一致**：`CONTAMINATED` 仍是同一常量（`colinhacks_zod::branch#3`、`global::style#3`、`global::noverbose#2`），`analyze.py:397` 对 agents 臂按 `r["id"]` 过滤，无按臂分支；三行在三个 agents 文件中都存在且均为答对。147 题、配对 147 题、`n=147` 三者一致。
5. **150→147 后的 n / 正确数 / CI**：三个 agents 臂都是 **145/147 = 98.6%**，Wilson 95% CI **[95.2, 99.6]**；与 `stats.json.agents` 逐字段一致。分组：非全局 143/144 = 99.3%，全局 3 题 2/3；每个臂的 2 个错误 = 1 个项目题 + 1 个 `global::uiverify` 题（DSH 的那道是 600.2 s 超时）。
6. **配对 McNemar 实现正确**：`analyze.py:130-136` 是标准双尾精确二项：`min(1, 2·Σ_{i≤min(b,c)} C(n,i)/2^n)`。复算 `10/1 → 0.01171875`、`0/1 → 1.0`、`3/2 → 1.0`，与 `stats.json.agents.<h>.vs_smem_paired.mcnemar_p` 和 README 的 `0.012 / 1.00 / 1.00` 一致。配对计数 `10/1、0/1、3/2` 也用独立脚本复现。
7. **`analyze.py` 逐字节复现**：临时副本运行后 `stats.json` 与包内文件 `cmp` 无差异，sha256 均为 `d9b763ad19ba...`；`agents` 块在输出中，且数值与 README 表一致（README 的「SMem vs AGENTS.md」是 SMem−AGENTS 方向，`stats.agents.*.vs_smem` 是 AGENTS−SMem 方向，二者符号相反但数值自洽）。
8. **生成器可复算**：`python3 code/gen_agents_md.py --corpus corpus --repos repos.json --out /tmp/genagents` 产出 28 个仓库目录（每个 12 条项目笔记 + 4 条全局笔记，16 个 bullet，927–959 B）+ `__global__`（4 个 bullet，282 B）；与 README「每仓库 12 条 + 4 条全局」「全文件不到 1 KB」一致。
9. **全局 5 题确实重跑过**：`git diff HEAD~1` 显示三个 agents 文件各只改了 5 行，正是 5 道 `__global__` 题；干净口径的全局题为 3 道（另 2 道是污染题）。

**主表复算值**（也可直接看 `stats.json.agents`）：

| Harness | n | correct | acc | Wilson CI | agents_only / smem_only | p |
|---|---:|---:|---:|---|---:|---:|
| Claude Code | 147 | 145 | 98.6% | [95.2, 99.6] | 10 / 1 | 0.01171875 |
| Codex CLI | 147 | 145 | 98.6% | [95.2, 99.6] | 0 / 1 | 1.0 |
| DSH | 147 | 145 | 98.6% | [95.2, 99.6] | 3 / 2 | 1.0 |

复算入口（第 7 条的逐字节检查，在包根执行）：
```sh
rm -rf /tmp/smem-check && mkdir -p /tmp/smem-check && cp -a . /tmp/smem-check/pkg
cd /tmp/smem-check/pkg && rm -rf .git && python3 code/analyze.py
cmp stats.json "$HOME/Documents/New project/smem-eval/stats.json" && echo BYTE_IDENTICAL
```

---

## 二、发现的问题

### Blocking

#### B1. 全局 5 题的 cwd 修复在包内没有落地；断言检查的是错路径，失败时会静默回退到非 git 目录

- 代码：`code/run_v5.py:6` 定义 `GLOBAL_REPO=BASE+'/globals'`；`code/run_v5.py:432-433` 对 `__global__` 用 `cwd=GLOBAL_REPO`，**但目录不存在时静默回退 `cwd=BASE`**。`code/agents_chain.sh:35-37` 却把 `__global__/AGENTS.md`、`CLAUDE.md` 复制到 `/home/agent/bench/`（bench 根），`:38-41` 断言的是 `/home/agent/bench/AGENTS.md`，**不是 cwd 实际使用的 `/home/agent/bench/globals/AGENTS.md`**。包内找不到任何 `mkdir`/`git init` `/home/agent/bench/globals` 的代码；`agents_chain.sh:84` 调用的 `$BENCH/run_v6.py` 也没有随包。
- 后果：如果 `globals/` 不存在，断言照样通过（它只检查 bench 根），然后 `run_v5.py` 回退到 bench 根——正是本次要修的非 git 目录；如果 `globals/` 存在但没有 AGENTS.md，断言也通过，而 cwd 里没有指令文件。这个 guard 没有守住它声称要守的东西。
- **更严重的是 README 的归因与包内转录相反**：README:72 说首次运行时这 5 题「由先验作答」。但旧版数据（`git show HEAD~1`）里 codex `global::uiverify#1` 的 err 明确引用 `/sindresorhus_execa/CLAUDE.md:7:- Verify the source before relying on a remembered code path or command.`；dsh `global::uilang#2` 的 err 写「The 28 repo files all say Chinese.」——它们是**搜到了兄弟仓库的指令文件**，不是靠先验。重跑后的新 err 仍在搜：codex `global::uilang#2` 是 `thin/date-fns_date-fns/node_modules/...`，dsh 是「grep "interfaces and docs" across all AGENTS」。claude agents 的 `global::uiverify#1` 答 `Verify it still exists.`，与 claude **none 臂**同一题的答案逐字相同，而笔记写的是「Verify the source before relying…」——这更像先验，不像读到了 globals 文件。故 README「逐题验证 harness 确实读到了指令」在包内没有可复核证据。
- 复算：
  ```sh
  grep -n "GLOBAL_REPO\|cwd=GLOBAL_REPO\|isdir(cwd)" code/run_v5.py
  grep -n "__global__\|/home/agent/bench/AGENTS.md\|run_v6" code/agents_chain.sh
  git show HEAD~1:data/agents/codex_agents.jsonl | grep 'global::uiverify#1'
  git show HEAD~1:data/agents/dsh_agents.jsonl | grep 'global::uilang#2'
  python3 - <<'PY'
  import json
  for h in ("claude","codex","dsh"):
      rows=[json.loads(l) for l in open(f"data/agents/{h}_agents.jsonl") if l.strip()]
      for r in rows:
          if r["repo"]=="__global__":
              print(h,r["id"],repr(r["answer"]),"rc",r["rc"],"lat",r["lat"])
  PY
  ```
- 影响：干净口径只有 3/147 是全局题；三个臂全局都是 2/3，**剔掉全部全局题后是 143/144 = 99.3%**，所以 98.6% 这个数字不靠全局题撑着，主结论不因 B1 崩。但「一处已修的缺陷」的叙述和「5 题都已验证读到指令」的声明必须撤回或补证据；guard 必须在真正的 cwd 上 fail-closed（`git -C "$GLOBAL_REPO" rev-parse` + `test -f "$GLOBAL_REPO/AGENTS.md"`），并禁止 `run_v5.py` 对 `__global__` 静默回退到 BASE。

#### B2. agents 臂的 prompt 与 smem/none 不是同一基底：去掉了 `Do not search`，并换成了「project instructions」指针；README 未披露

- 代码：`code/run_v5.py:320-337`。agents 分支返回 163 字符的 prompt，smem/none 分支返回 352 字符的 prompt；agents 版**没有** `Do not search the filesystem or the web.`，且把「Team/project notes are available via `/home/agent/bench/smem`」换成了「consult the project instructions」。
- 文档：README:25 仍写「两臂提示词逐字相同（`run_v5.py` 的 `prompt_for()` 不读取条件变量）」——函数现在确实读取 `cond`（`run_v5.py:325`），这句话对第三个条件已不成立。README:36 说「最后一句 `Do not search` 在两臂都下发」——只对 smem/none 成立；agents 臂没有。README:52 的「语料内容完全相同……**只是**以纯 Markdown 列表的形式写在……」把 prompt 差异整个略去了。
- 数据反证：dsh 的 none 行有 65 条 err 含 `Team/project notes`、67 条含 `Do not search`；`data/agents/dsh_agents.jsonl` 有 5 条 err 含 `consult the project instructions`，**0 条**含 `Do not search`。agents 臂因此可以在文件系统里搜索（codex 的 err 出现 `thin/date-fns…`，dsh 出现「grep across all AGENTS」，codex `global::uiverify#2` 的 err 甚至出现 `<!-- smem:end -->` 和 `smem-run` wrapper 片段）。这已经不是「harness 自然加载 AGENTS.md」这一条机制。
- 复算：
  ```sh
  sed -n '320,337p' code/run_v5.py
  grep -c "Do not search the filesystem" data/agents/*.jsonl data/*_none.jsonl
  grep -c "consult the project instructions" data/agents/*.jsonl
  grep -n "prompt_for()" README.md
  ```
- 影响：交付机制（自动加载 vs 工具检索）和「能不能搜文件系统」被绑在一起，Claude 上 agents 高 6.1pp 的显著结果可以部分或全部由 prompt/搜索许可解释。这是设计层的混淆，不是措辞问题；要么给三个臂同一段 prompt（保留 `Do not search`，只把「consult those notes」改成对三个臂都中性的表述），要么在 README 明写差异并做一个 prompt 敏感性对照。

### Major

#### M1. 比较基准选的是主轮（11-28），而 agents 臂是按交错轮（11-30）的调度跑的；换基准后 DSH 的配对结果从 p=1 变成 p=0.125

- 时间：`data/agents/*.jsonl` 由 11-30 19:48 的 c3cc8ff 引入、12-01 11:49 重写 5 行；`data/*_smem.jsonl` 是 11-28 23:22；`data/interleaved/*` 是 11-30 07:10（dsh_none 08:50）。三者不是同一次调度。README 的第三条件表用的是主轮 clean（`92.5 / 99.3 / 98.0`），而 agents 的序列化顺序与交错轮**逐行相同**（见可复算项 3）——它实际上和交错轮共用 blocks，却和主轮比。
- 换基准的复算（147 题、同一 `id` 配对）：
  | Harness | 对主轮 smem（README） | 对交错轮 smem |
  |---|---|---|
  | Claude | 10 / 1，p=0.01171875 | **12 / 1，p=0.00341797** |
  | Codex | 0 / 1，p=1.0 | **2 / 1，p=1.0** |
  | DSH | 3 / 2，p=1.0 | **6 / 1，p=0.125** |
- 这不是说交错轮才是「正确」基准，而是说 **README 只报了一个基准，而两个基准给出的配对计数和 p 值差异足以改变「打平」的叙述**（DSH 从 3/2 净差 1 题变成 6/1 净差 5 题；Codex 从 0/1 变成 2/1）。README 自己在 §「交错重跑」里说两轮变化 2–4pp 且不显著——那正是这里必须披露的漂移量级。`code/agents_chain.sh:17-18` 的注释「upstream drift is shared」也只对三个 agents 臂成立，**不覆盖与 smem/none 的比较**。
- 复算：
  ```sh
  ls -l data/agents/*.jsonl data/*_smem.jsonl data/interleaved/*_smem.jsonl
  python3 - <<'PY'
  import json
  from math import comb
  exec(open("code/analyze.py").read().split("def main()")[0])
  key=json.load(open("data/answers.json"))
  CONT={"colinhacks_zod::branch#3","global::style#3","global::noverbose#2"}
  def load(p): return [json.loads(l) for l in open(p) if l.strip()]
  def ok(r): return r["rc"]==0 and (grade(r["answer"],key[r["fid"]]["answer"]) or eq_ok(r["answer"],key[r["fid"]]["answer"]))
  def mc(b,c):
      n=b+c
      return 1.0 if n==0 else min(1.0,2*sum(comb(n,i) for i in range(min(b,c)+1))/2**n)
  for h in ("claude","codex","dsh"):
      ag=[r for r in load(f"data/agents/{h}_agents.jsonl") if r["id"] not in CONT]
      for label,p in (("main",f"data/{h}_smem.jsonl"),("interleaved",f"data/interleaved/{h}_smem.jsonl")):
          sm={r["id"]:r for r in load(p)}
          b=sum(1 for r in ag if ok(r) and not ok(sm[r["id"]]))
          c=sum(1 for r in ag if not ok(r) and ok(sm[r["id"]]))
          print(h,label,b,c,mc(b,c))
  PY
  ```
- 影响：Claude 的「显著」在两个基准下都成立（p=0.0117 / 0.0034），方向也一致；但 DSH 的「打平」依赖主轮基准（p=1），换成交错轮就是 6/1、p=0.125。README 至少要并列两个基准，或说明为什么主轮是 primary；最干净的做法是把 agents 臂与 smem/none 放进同一轮 blocks 重跑。

#### M2. 把「未检出显著差异」写成「打平 / 不依赖」，是等价性结论，但没有任何等效界值或等效检验

- 文档：README:68「一个纯文本指令文件与 SMem 打平」；README:74「这个增益不依赖具体用 SMem 还是纯文本文件」；README:362「该条件与 SMem 打平」；`report.html:444` 同句。这些是**等价性**陈述，但统计上做的是 superiority McNemar：不拒绝零假设 ≠ 等效。
- 数字：按 `b,c` 的配对差值（AGENTS−SMem）做近似 95% CI（Wald）：
  | Harness | 差值 | 95% CI |
  |---|---|---|
  | Claude | +6.1pp | **[+1.8, +10.4]** |
  | Codex | −0.7pp | **[−2.0, +0.7]** |
  | DSH | +0.6pp | **[−2.3, +3.7]** |
  Claude 的区间不含 0，且 README 自己写了「Claude 上还高 6.1pp（p=0.012）」——同一张表里「打平」和「显著更高」并存，措辞自相矛盾。Codex/DSH 的区间宽度约 2.7–6.0pp，但 README 没有给等效界值，无法判断这算不算「等效」。
- 天花板：agents 98.6% 对 SMem 92.5–99.3%，两端都贴近 100%，147 题的检验对「小差异」本来就没有多少功效；「未检出」很可能是功效不足，不是等价。
- 复算：
  ```sh
  python3 - <<'PY'
  import math
  for name,(b,c) in {"claude":(10,1),"codex":(0,1),"dsh":(3,2)}.items():
      n=147; d=(b-c)/n; var=(b+c)/n-d*d; se=math.sqrt(var/n)
      print(name,"%.2f%% [%.2f, %.2f]"%(100*d,100*(d-1.96*se),100*(d+1.96*se)))
  PY
  ```
- 影响：改写成「未检出显著差异；不能声称等效」即可保留「笔记可读」的主结论。若要保留「打平」，需预先给定非劣界值（例如 ±5pp）并做 TOST/非劣检验，且并列两个基准（M1）。当前写法会被外部审稿人直接抓住。

### Minor

#### m1. 文档与元数据没有跟着第三个条件同步

- `stats.json.meta.runs` 仍是 `900`（`code/analyze.py:172`），README:9、README:463 也写「900 次」；但 `gen_report.py:517` 的页脚写「1350 次运行 · 150 题 × 3 harness × 3 条件」。三者不一致。
- README:19 的设计表「条件」仍只有「有项目记忆 vs 无项目记忆」，没有第三个条件；§8 的文件清单（README:407-430）没有 `data/agents/`、`code/agents_chain.sh`、`code/gen_agents_md.py`。
- `report.html:440-441` 的表头是「SMem − AGENTS.md」，但数值是 `+6.1 / −0.7 / +0.6`，等于 AGENTS−SMem；README 的同一列是 `−6.1 / +0.7 / −0.6`。`gen_report.py:168` 用的也是 `_v["vs_smem"]`（AGENTS−SMem）。符号与表头相反。
- 复算：
  ```sh
  python3 -c "import json;print(json.load(open('stats.json'))['meta'])"
  grep -n "900 次\|1350" README.md gen_report.py report.html
  grep -n "SMem − AGENTS" report.html gen_report.py
  ```
- 影响：读者无法从 §8 的清单找到第三个条件的执行文件；「900 次」与「1350 次」会让人怀疑是否漏跑/多跑。

#### m2. agents 的 98.6% 含每臂 1 条 `eq_ok` 等价判对；关闭等价规则后是 144/147 = 98.0%，README 未披露

- `data/agents/*.jsonl` 每臂有 1 条 `uiverify` 转述（如 `Verify the source` / `Verify against current source.`）靠 `eq_ok` 判对；`grade()` 单独只给 144/147。README §6.1 对记忆臂给了「430 vs 435」的等价规则敏感性，第三条件一节没有给对应脚注。
- 复算：
  ```sh
  python3 - <<'PY'
  import json
  exec(open("code/analyze.py").read().split("def main()")[0])
  key=json.load(open("data/answers.json"))
  CONT={"colinhacks_zod::branch#3","global::style#3","global::noverbose#2"}
  for h in ("claude","codex","dsh"):
      rs=[json.loads(l) for l in open(f"data/agents/{h}_agents.jsonl") if l.strip() and json.loads(l)["id"] not in CONT]
      print(h,sum(1 for r in rs if r["rc"]==0 and grade(r["answer"],key[r["fid"]]["answer"])),len(rs))
  PY
  ```
- 影响：不改结论，但 98.6% 与 98.0% 的差别应在表下注明，否则「三个臂完全一样 98.6%」会显得比实际更整齐。

#### m3. 配对检验仍是题级独立；147 题来自 125 个 fid，其中 21 个 fid 有 2–3 题

- `stats.json.agents.<h>.vs_smem_paired` 的 `n=147` 是题目数，不是事实数；`analyze.py:437-439` 没有按 `fid` 聚类。Claude 的 10 个 agents-only 恰好是 10 个不同 fid，所以 Claude 的 p 没有被聚类放大；但 DSH（主轮 3/2、交错轮 6/1）、Codex（主轮 0/1、交错轮 2/1）没有做同样的检查，也没有 cluster-robust 区间。
- 复算：
  ```sh
  python3 - <<'PY'
  import json,collections
  CONT={"colinhacks_zod::branch#3","global::style#3","global::noverbose#2"}
  rs=[json.loads(l) for l in open("data/agents/claude_agents.jsonl") if l.strip()]
  c=collections.Counter(r["fid"] for r in rs if r["id"] not in CONT)
  print(len(c),{k:v for k,v in c.items() if v>1})
  PY
  ```
- 影响：minor；建议在 agents 块补一个按 fid 聚类的敏感性（与主分析已有的 `cluster_ci` 对齐），至少在表下注明「题级、非事实级」。

#### m4. `check_binding("agents")` 只断言「不是真 store」，没有断言「是空 store」

- `code/run_v5.py:91-101`：agents 分支读 wrapper，只检查 `real in txt` 就 abort；如果 wrapper 指向第三个 store（或不存在但被 fallback 到别处），断言不会失败。它证明的是「没绑真库」，不是「绑了空库」。
- 复算：`sed -n '87,101p' code/run_v5.py`
- 影响：minor；建议同时 `assert STORE_BY_ARM['none'] in txt`，或直接断言 wrapper 与 `SMEM_EVAL_EMPTY` 一致。

#### m5. `analyze.py` 的 agents 块有一个未使用变量，且没有断言 `n==147`

- `code/analyze.py:401` 的 `ken = out["clean"]["%s_smem" % h]["correct"]` 从未使用；`rs` 若少一行，`n` 会静默变成 146，`acc` 分母随之缩小，而不会报错。
- 复算：`grep -n "ken =" code/analyze.py`；`python3 -c "import json;print(json.load(open('stats.json'))['agents'])"`
- 影响：minor；加 `assert len(rs)==147`，删掉 `ken`。

#### m6. 生成器的 `--keep` 分支和实际调用没有随包；「可复算」只到「能重跑生成器」，不到「能重放出当时的文件」

- `code/gen_agents_md.py:105-116` 说有两个仓库自带上游 `AGENTS.md`/`CLAUDE.md`，用 `--keep` 时把生成内容追加到上游文件后面；但包内没有记录实际是否用了 `--keep`、`--keep` 指向哪个目录，生成的 `AGENTS.md`/`CLAUDE.md` 也没有作为数据随包。`agents_chain.sh` 只假设 `/tmp/agents2/__global__/AGENTS.md` 已存在，不调用生成器。
- 复算：`grep -n "keep" code/gen_agents_md.py`；`ls data/agents`；`grep -n "agents2" code/agents_chain.sh`
- 影响：minor；把生成命令（含 `--keep` 与否）写进 README，或把 29 个 `__global__`/仓库的生成文件（或其 sha256）随包。

#### m7. DSH agents 的 1 条 600 s 超时计入答错，但第三条件表没有披露

- `stats.json.agents.dsh.timeouts = 1`；对应 `data/agents/dsh_agents.jsonl` 的 `global::uiverify#2`（`rc=-1`、`lat=600.2`）。主分析的 ITT 口径有专门披露，第三条件表只写 98.6%，没有说这 1 条是超时。
- 复算：
  ```sh
  python3 -c "import json;print(json.load(open('stats.json'))['agents']['dsh'])"
  grep 'global::uiverify#2' data/agents/dsh_agents.jsonl
  ```
- 影响：minor；在表下加一句「DSH 的 145/147 含 1 条 600 s 超时，按 ITT 计错」。

---

## 三、总体判定

**request changes。**

- **必须改（blocking）**
  1. B1：把 `globals/` 的创建、文件放置和 `git init` 写进可执行链路；guard 改成检查 `$GLOBAL_REPO/AGENTS.md`；`run_v5.py` 对 `__global__` 禁止静默回退；撤回或补证据 README:72 的「由先验作答 / 逐题验证」。数值上 3/147 不影响 98.6%，但「已修」这句话现在不能带着走。
  2. B2：三个臂用同一段 prompt（保留 `Do not search`，只改 memory 指针），或在 README 明写 agents 臂的 prompt 差异并做一个 prompt 敏感性对照；同时修正 README:25 的「不读取条件变量」。
- **强烈建议（major）**
  3. M1：并列「对主轮」与「对交错轮」两套配对表，或把 agents 臂与 smem/none 放进同一轮 blocks 重跑；解释为什么主轮是 primary。当前 DSH 的「打平」只在主轮基准下成立。
  4. M2：把「打平 / 不依赖」改成「未检出显著差异；本评测不足以证明等效」，或补非劣界值 + TOST；Claude 的显著差异要在同一段里说清方向。
- **可以合并后再补（minor）**：m1 文档/元数据、m2 `eq_ok` 脚注、m3 聚类敏感性、m4 空库断言、m5 `ken`/`n` 断言、m6 生成命令、m7 DSH 超时披露。

**仍然成立、不要改坏的部分**：`145/147 = 98.6%` 与 `stats.json` 逐位一致；`analyze.py` 在临时副本逐字节复现；McNemar 实现正确；污染题剔除对三个臂对称；agents 与 smem/none 是同一批 150 题、同一批 147 题；agents 臂确实显著高于无记忆臂（+89–91pp）。主结论「让 agent 读到团队约定能提升 85–91pp，增益主要来自笔记可读」可以保留；**不能保留的是「纯文本文件与 SMem 等效」这一强表述**，以及「全局 5 题已修并逐题验证」这一未经包内证据支持的声明。
