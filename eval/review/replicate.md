# SMem 评测包 · 独立复现审查

- 审查对象：`$HOME/Documents/New project/smem-eval`
- 审查时间：2026-11-29 11:04–11:25（Asia/Shanghai）
- 审查机：macOS（非评测机）· Python 3.14.7 · `shasum`（SHA-256）
- 审查方式：全部结论来自实际命令执行；未采信 README 自述。凡未执行的项目在文末注明原因。
- 交付版本基准：以 **10:25–10:55 交付时** 的文件为准（`code/analyze.py` = `c4422bad…`，`code/run_v5.py` = `8774ec0f…`）。评审期间包被外部改动，见 §0.2。

---

## 0. 结论

### 0.1 复现等级判定

> **只能复算统计层，而且只是统计层的一部分；执行层完全不可复现；且交付包未冻结。**

| 层级 | 能否复现 | 依据 |
|---|---|---|
| 统计层（由已发布的 900+900 条记录复算正确率/CI/配对检验） | **能，但不完整**。`analyze.py` 输出与 `stats.json` 完全一致；但 `stats.json` 的 `audit` 块是硬编码常量，`replication` 为空、`timeout_probe` 缺失，报告引用的 25.3% / 616 / 1382 无任何工件可复算。 | §2.1、§4 |
| 执行层（重跑 150 题 × 3 harness × 2 条件） | **不能**。28 个仓库快照、记忆库内容、`smem` 二进制、harness 配置、凭据、`iso-run`/`smem-run`/`wrap.sh`、`aproxy` 全部不在包内；脚本含 `$HOME`、`/home/memstore`、`/root/bench-secret` 等评测机绝对路径。 | §3 |
| 抽样层（150/1020 题是怎么抽的） | **不能**。题池与随机种子均未发布（README §4.5-6 自认）。 | §4 |
| 审计层（"零泄漏""零分歧""616 处命中"等） | **不能**。除 `void/README.md` 外无审计日志、无扫描器、无隔离脚本原件。 | §4 |

一句话：**这个包能让人核对"作者算出来的百分比对不对"，不能让人验证"这些百分比是怎么产生的"。**

### 0.2 必须先说明：评审期间这个包被改动了（阻断级）

我在 11:05 首次校验时 **18/18 全部 OK**；到 11:14 再校验，`code/run_v5.py` 已 FAILED；11:19 之后 `code/analyze.py` 也 FAILED。改动/新增如下（`find -newermt`）：

| 时间 | 文件 | 变化 | 是否在 MANIFEST |
|---|---|---|---|
| 11:13 | `code/run_v5.py` | 112 行 → 225 行；`sudo -u agent` 改为 `sudo -n /usr/local/bin/iso-run`；新增 `check_binding` / `answers_on_disk` / `seal_audit` | 是（但哈希已不符） |
| 11:13 | `code/phase_sub.sh` | 新增（分片执行器） | **否** |
| 11:13 | `code/guard/{iso-run,smem-run,wrap.sh}.txt` | 新增（wrapper 存根） | **否** |
| 11:17 | `code/guard/README.md` | 新增（说明 wrapper 与权限模型） | **否** |
| 11:19 | `code/analyze.py` | 新增 `effect_ci`（Newcombe）与 `noninferable_check` | 是（哈希已不符） |

**当前状态：`python3 code/analyze.py` 直接崩溃**（README §7 让读者跑的就是这条命令）：

```
$ python3 code/analyze.py
Traceback (most recent call last):
  File ".../code/analyze.py", line 317, in <module>
    main()
  File ".../code/analyze.py", line 278, in main
    "ci": _newcombe(a1["k"], a1["n"], a2["k"], a2["n"])}
KeyError: 'k'
```

而且修掉 `KeyError` 也仍会崩：新代码用了 `math.sqrt`，但文件头只有 `import json, os, statistics, sys`，**没有 `import math`**。两处独立缺陷说明这段补丁从未被执行过。

对复现的含义（这是本次审查最重要的一条）：

1. **包没有冻结版本。** 同一份包在不同时刻校验得到不同结果，"完整性校验通过"不可复现。
2. 交付时的 `run_v5.py`（`sudo -u agent`）与数据里的 `err` 字段（`sudo -n /usr/local/bin/iso-run`）**对不上**；11:13 的新版才对得上。也就是说，**产出这批数据的 runner 是在审查开始之后才被放进包的**（见 §3.5）。
3. 交付时 `analyze.py` 能跑通并与 `stats.json` 一致；**现在跑不通**。下文 §2.1 的结论基于交付版，并已在 `/tmp/smem_verify/` 保留交付版快照（`analyze.py` = `c4422bad…`，`run_v5.py` = `8774ec0f…`），可复查。

---

## 1. 任务 1：运行 `python3 code/analyze.py`，与 `stats.json` 核对

### 1.1 结果：一致（交付版）

```
$ python3 code/analyze.py
wrote .../stats.json
  claude_smem  137/150 =  91.3%  CI [85.7, 94.9]  timeouts 0
  codex_smem   148/150 =  98.7%  CI [95.3, 99.6]  timeouts 0
  dsh_smem     145/150 =  96.7%  CI [92.4, 98.6]  timeouts 0
  claude_none   13/150 =   8.7%  CI [5.1, 14.3]  timeouts 23
  codex_none    16/150 =  10.7%  CI [6.7, 16.6]  timeouts 0
  dsh_none      14/150 =   9.3%  CI [5.6, 15.1]  timeouts 72
[exit=0]
```

6 个臂与 README §2 表格、`stats.json` 逐项一致：91.3 / 98.7 / 96.7 vs 8.7 / 10.7 / 9.3，CI 也一致。其余派生统计同样复算通过：

| 项 | `analyze.py` 结果 | README 声称 | 一致 |
|---|---|---|---|
| 配对检验 smem_only / none_only / p | 124/0/9.4e-38；132/0/3.7e-40；131/0/7.3e-40 | 同 | ✅ |
| 不可推断子集（99 题） | 对照 3.0/3.0/1.0%，记忆 96.0/98.0/98.0% | 1.0–3.0% / 96.0–98.0% | ✅ |
| 可推断子集（51 题） | 对照 19.6/25.5/25.5%，记忆 82.4/100/94.1% | 19.6–25.5% / 82.4–100% | ✅ |
| 空仓库快照（98 题） | 7.1–8.2% / 94.9–100% | 同 | ✅ |
| 有源码+全局（52 题） | 11.5–15.4% / 84.6–96.2% | 同 | ✅ |
| 剔除 genfiles（136 题） | 90.4/4.4、98.5/5.9、96.3/3.7 | 同 | ✅ |
| 第一轮对比（run1） | 90.0 / 11.3 / 98.0 / 13.3 / 96.0 / 20.7 | 同 | ✅ |
| 失败模式 | claude 13/0/0、codex 1/1/0、dsh 5/0/0 | 同 | ✅ |
| 唯一事实数 | 128 | 128 | ✅ |

额外的正面验证（这些我做了、README 没要求）：

- **4.4 节"430 条正确答案 100% 是答案键逐字副本"成立**：我逐条比对 `clean(answer)==clean(key)`，430/430 = 100.0%。
- **"1 道题题干泄露答案"成立**：按词边界扫描 150 题，非 yes/no 答案中只有 `colinhacks_zod::branch#3`（题干含 `main`）命中，恰好 1 条。
- **"全答每类众数可得 43.3%"成立**：我按类别取众数作答，得 65/150 = 43.3%。
- **两套判分实现"零分歧"的方向成立**：我把 `analyze.grade` 与 `grade_v5.grade` 在包内**全部 2835 条**可判分记录上逐一对比，0 分歧（但见 §4 关于 n=1382 的问题）。

### 1.2 问题：这条"核对"是自指的，而且会破坏被核对对象

`analyze.py` 第 265–266 行无条件写回：

```python
dest = os.path.join(HERE, "..", "stats.json")
json.dump(out, open(dest, "w"), indent=1, ensure_ascii=False)
```

README §7 却写"**输出应与 `stats.json` 完全一致**"——读者一执行，参照物就被覆盖了。`stats.json` 又不在 MANIFEST 里（§2.3），被覆盖后无法发现。

我如何证明"覆盖后内容未变"（而不是嘴上说没变）：

1. 重跑两次，`sha256(stats.json)` 均为 `3c3a9332…`，输出确定（bootstrap 固定 `seed(7)`）。
2. 把包复制到 `/tmp/smem_verify`，用重算后的 `stats.json` 跑 `gen_report.py`，产物与随包 `report.html` **逐字节相同**。`report.html` 是 10:25 由原始 `stats.json` 生成的，因此可反推：重算的 `stats.json` 与原始内容一致，`report.html` 也可由 `stats.json` 重建（`report.html` 无任何外链，自包含 ✅）。

但流程缺陷是真实的：**"独立复算"脚本不应写回被比对文件**。应提供 `--check`（只比对、不写）或 `--out`。

> 透明披露：我执行 `analyze.py` 时确实改写了 `stats.json` 的 mtime（10:25 → 11:05 → 之后），内容哈希始终为 `3c3a9332…`。11:19 这个 mtime 不可能来自当前版本 `analyze.py`（它会在写盘前崩溃），具体来源未确认，内容同样未变。

---

## 2. 任务 2：`shasum -a 256 -c data/MANIFEST.sha256`

### 2.1 从包根执行：交付时 18/18 OK，现在 2 项失败

```
$ shasum -a 256 -c data/MANIFEST.sha256      # 11:05，交付版
data/claude_none.jsonl: OK
...（18 行全 OK）
[exit=0]

$ shasum -a 256 -c data/MANIFEST.sha256      # 11:20，当前
code/run_v5.py: FAILED
code/analyze.py: FAILED
shasum: WARNING: 2 computed checksums did NOT match
```

### 2.2 README 给的命令本身是错的

README §7 写的是：

```sh
cd data && shasum -a 256 -c MANIFEST.sha256
```

实测 **18 个文件全部 FAILED**，`exit 1`：

```
data/claude_none.jsonl: FAILED open or read
...
shasum: WARNING: 18 listed files could not be read
```

原因：清单里的路径是**包根相对**（`data/...`、`code/...`），在 `data/` 里执行必然找不到。这是读者照做就会撞上的第一个坑。

### 2.3 覆盖缺口：18 项里漏了 16 个文件，包括被直接依赖的关键输入

| 未纳入 MANIFEST 的文件 | 为什么关键 |
|---|---|
| **`repos.json`** | `analyze.py` 第 77 行直接读取它算 `empty_repo` / `has_source` 子集。改掉它可在不被校验发现的情况下改变 §2.5 的切分结论。 |
| **`stats.json`** | 被比对对象本身；且会被 `analyze.py` 覆盖。 |
| **`code/phase3.sh`** | 唯一的阶段控制脚本（清场、建空库、绑定 store、起分片）。 |
| **`report.html`** | 对外报告本体，包含 MANIFEST 未覆盖的叙述与数字。 |
| **`gen_report.py`** | `report.html` 的生成器。读者若要验证报告不是手改的，必须能重跑它——它甚至没在 README 的目录清单里。 |
| `data/void/*`（5 个） | `void/README.md` 的数字声称与这些文件对应（我复核发现有一条对不上，§3.6）。 |
| `data/legacy_replicates/*`（5 个） | 报告引用的 95.3% / 12.0% / "±4.7pp" / 600.1s×3 全部出自这里。 |
| `README.md` | 叙事本体。 |

另：`code/guard/*`、`code/phase_sub.sh` 是 11:13 后新增的，自然也不在清单内（§0.2）。

结论：MANIFEST 只保护了"原始 jsonl + 题/答案 + 4 个 py"，**没有保护任何让结论成立的派生链路**；且清单本身不带版本号/生成时间，无法判断它对应哪一版包。

---

## 3. 任务 3：README「复现」章节能否让人从零跑起来？

**不能。** 逐层看：

### 3.1 28 个仓库快照：不在包内，也无法按 commit 还原

- 交付时全包 39 个文件、1.4 MB，没有任何仓库目录、`.git` 或源码（`find . -type f | wc -l` = 39；评审期间新增的 `phase_sub.sh`/`guard/` 不含仓库数据）。
- `repos.json` 只有 `url / files / bytes / digest`，**没有 commit SHA、没有分支、没有 tag**。即使能出网，也不知道该 checkout 哪个提交。
- 19/28 个仓库的 `digest` 是 `e3b0c44298fc1c14`，即 `sha256("")` 的前 16 位——对应"快照里 0 个文件、只留 `.git`"的实验设计。**这个状态无法从 GitHub 复原**：正常 clone 会带工作区，而"空工作区 + 保留 git 元数据"是人为构造的，构造脚本没发布。
- `digest` 的算法未文档化（我推测是文件内容拼接后的 sha256 截断），无法验证。

→ **"执行"这一层不可复现，只剩"统计"这一层。** 使用 28 个快照的那 145 道题（98 空快照 + 47 有源码）在别人机器上根本无法重跑。

### 3.2 记忆库内容与 `smem` 二进制：不在包内（这是最致命的）

两臂唯一的自变量是"有没有记忆笔记"。包内：

- **没有任何 note 文件**（全包 `.md` 只有 `README.md`、`data/void/README.md`、`code/guard/README.md` 与本 `review/`）。
- **没有 `smem` 二进制**，也没有它的源码、版本号或接口契约（只能从 `guard/smem-run.txt` 反推出 `index/read/search/status/...` 几个子命令）。
- 没有 `/home/memstore/store` 与 `/home/memstore/empty` 的内容。空库可以重建（`global/MEMORY.md` 一行），**有记忆的库不能**。

即使拿到 28 个仓库，也无法复现记忆臂——因为让 91.3% 成立的那份记忆根本不在包里。`answers.json` 只是判分答案键，不等于笔记原文（notes 还含文件名、topic、其它事实）。

### 3.3 harness 配置 / 凭据 / 隔离组件：不在包内

`run_v5.py`、`phase3.sh` 依赖但未发布的东西：

| 依赖 | 引用位置 | 包内 |
|---|---|---|
| `claude` / `codex` / `dsh` 三个 CLI 及版本 | `run_v5.py:161-174` | 否（README §8 只给版本号，无安装来源） |
| `cfg/claude_{smem,none}.json`、`cfg/codex_*.toml`、`cfg/claude-code-config/` | `phase3.sh:49-52` | 否 |
| `wrap.sh` 模板、`/usr/local/bin/smem-run` | `phase3.sh:66-67` | 11:13 后才有 `.txt` 存根；交付时无 |
| `/usr/local/bin/iso-run`（私有 `/tmp` 的实现） | 数据 `err` 字段、`run_v5.py`（新版） | 11:13 后才有 `.txt` 存根；交付时无 |
| `aproxy.py`（协议转换代理，`void/README.md` 的核心事故对象） | `void/README.md`、`phase3.sh:28-31` | **完全没有**，连存根都没有 |
| `shim.py` | `phase3.sh:29` | **没有** |
| `.dsh/.credentials.yaml`（API key） | `run_v5.py:172` | 否（合理，但无"如何配置"的说明） |
| `cordis.patch.yml`（dsh profile） | `run_v5.py:6` | 否 |
| sudoers 规则、`agent` / `memstore` 两个用户、UID 1001 | `phase3.sh` 全文、`guard/README.md` | 否（`guard/README.md` 只描述，无创建脚本） |
| PyYAML | `run_v5.py:171` | 无 `requirements.txt` |

### 3.4 实测：四个"可执行"脚本，三个立刻失败

```
$ python3 code/run_v5.py --h claude --cond smem --n 1
FileNotFoundError: [Errno 2] No such file or directory: '/home/agent/bench/questions.json'

$ python3 code/grade_v5.py data/claude_smem.jsonl
subprocess.CalledProcessError: Command '['sudo', 'cat', '/root/bench-secret/ANSWERS_SECRET.json']'
  returned non-zero exit status 1

$ python3 code/mkstats.py
FileNotFoundError: [Errno 2] No such file or directory: '$HOME/bench/grade_v5.py'
```

- `grade_v5.py` 作为"公开判分器"**独立不可运行**：答案键写死在 `/root/bench-secret`，必须 `sudo`。它甚至会在输入旁写 `*_graded.json`（污染数据目录）。README §5 说"判分数值可复算：`code/grade_v5.py` + 公开的 `data/answers.json`"——**这两者在该脚本里没有任何连接**，能复算是因为 `analyze.py` 内联了另一份判分代码。
- `phase3.sh` 第 7 行 `cd $HOME/bench` 就会失败；后续 `sudo rm -rf`、`pkill`、`grep` 答案串等均依赖评测机。

> **我没有执行 `phase3.sh` / `phase_sub.sh`**：它们含 `pkill -f run_v5.py` 与 `sudo find /tmp -mindepth 1 ... -exec rm -rf`，在审查机上执行会破坏宿主 `/tmp`。仅做 `bash -n`（语法 OK）与静态路径核对。这是一个诚实的取舍：**任何理智的第三方都不会为了复现去跑这两个脚本。**

### 3.5 数据来源与交付版 runner 对不上（高）

两个臂的 88 条失败记录的 `err` 字段直接暴露了实际调用方式：

```json
"Command '['sudo', '-n', '/usr/local/bin/iso-run', 'env',
 'PATH=/home/agent/tools/bin:...', 'HOME=/home/agent/cells/claude_none',
 'claude', '-p', 'Team/project notes are available via `/home/agent/bench/smem` ...',
 '--output-format', 'json', '--dangerously-skip-permissions']'
 timed out after 600 seconds"
```

而**交付版** `run_v5.py` 构造的是：

```python
subprocess.run(['sudo','-u','agent']+env+cmd, ...)
```

`iso-run` 在交付版 `code/` 中零引用、包内不存在。命中数：`claude_none` 23 条 + `dsh_none` 65 条 = **88 条**，全部指向 `iso-run`。

也就是说：**交付的 `run_v5.py` 不是产出这批数据的那个 runner**（至少不是同一版本）。11:13 的新版改用 `iso-run` 后才对得上——但新版不在 MANIFEST 里，且带残留死代码：

```python
if a.h==a.h and (i%25==0):   # i is defined below; see loop rewrite
    pass
```

这是"边改边发"的直接证据。另：新版 `run_v5.py` 仍有 `MODE`、`CFG` 两个定义后从未使用的常量（交付版还有 `SECRET` 也未使用），说明这些文件没有经过一次完整 lint/试跑。

### 3.6 README 缺的"从零跑起来"要素清单

- 无安装步骤（三个 CLI 从哪装、什么版本、如何登录）。
- 无依赖声明（Python 版本、PyYAML）。
- 无数据获取路径：README 从未说"仓库快照在哪下载"——因为根本没有。
- 无 store 构建步骤（记忆笔记从哪来、怎么灌进 `smem`）。
- 无用户/权限/ sudoers 创建步骤。
- 无模型端点配置（`deepseek-v4.1-flash` 经什么网关；`aproxy` 是必需组件却完全缺席）。
- 无容器化/一键脚本；`phase3.sh` 硬编码了作者的用户名与目录。
- 未知 `rc` 语义：`-1` 是什么、`1` 是什么，README 与代码都没写（见 §4.2）。
- README §7 的目录清单本身有错：`analyze.py` 列了两次；漏了 `gen_report.py`、`repos.json`；把 `run_v5.py` 描述成"按 id 跑一题"，实际是 `--idx/--n` 分片跑 25 题。

---

## 4. 任务 4 与统计口径复核：`void/`、`legacy_replicates/` 及数字偏差

### 4.1 `data/void/`：有说明，且 3/4 数字对得上

`data/void/README.md` 写清了作废原因（`aproxy` 无界重试把 429 拖成 600s 超时）、影响与修复，质量不错。我逐文件复核：

| 文件 | `void/README` 声称 | 实测 | 一致 |
|---|---|---|---|
| `claude_none_v2.jsonl` | 149/150 超时 | 150 行，149 条 rc≠0 | ✅ |
| `dsh_smem_v2.jsonl` | 62/150 超时，正确率 56.7% | 150 行，62 条 rc≠0，正确率 56.7% | ✅ |
| `dsh_none_v2.jsonl` | 82/100 超时 | 100 行，82 条 rc≠0 | ✅ |
| `claude_none_v2_degraded.jsonl` | 9/28 超时，成功题中位 173s | **32 行，10 条 rc≠0，成功题中位 79.6s** | ❌ |

`degraded` 这条对不上：行数（32 vs 28）、超时数（10 vs 9）、中位耗时（79.6s vs 173s）全不一致。可能是文件后来又被追加（"degraded" 本身是半成品），但说明里没有更新，读者无法判断该信哪个。

### 4.2 `data/legacy_replicates/`：**没有任何说明文件**（中）

目录里 5 个 jsonl，没有 README、没有 run 时间、没有配置快照。顶层 README 只有一行"第一轮的重复测量记录（已被正式数据取代，仅存档）"，但没回答：

- 为什么 `codex_none_v2` 在 `legacy_replicates/`，而 `claude_none_v2` / `dsh_none_v2` 在 `void/`？边界是什么？
- 为什么 `claude_smem_v2`、`codex_smem_v2`、`dsh_smem_v2` 在这里，而 `void/dsh_smem_v2.jsonl` 同名同臂却在 `void/`？（同名的两份文件，一个是"存档重复测量"，一个是"作废"，语义完全相反，靠目录区分却不解释）
- `dsh_none_retry_probe.jsonl` 是"超时探针"（3 条 600.1s），既不是重复测量也不是作废运行，为什么放在这里？

我按正式口径复算这些文件：`claude_smem_v2` 94.0%、`codex_none_v2` 12.0%、`codex_smem_v2` 93.3%、`dsh_smem_v2` 95.3%、probe 3 条全 600.1s 超时。报告引用的 95.3% 与 12.0% 由此而来，**数值本身成立**（但见 §4.4 的路径 bug）。

### 4.3 `analyze.py` 的两个"死分支"

```python
p = os.path.join(DATA, "%s_%s_v2.jsonl" % (h, c))          # data/*_v2.jsonl —— 不存在
pp = os.path.join(DATA, "dsh_none_retry_probe.jsonl")      # data/dsh_none_retry_probe.jsonl —— 不存在
```

实际文件在 `data/legacy_replicates/`（probe 也是）与 `data/void/`。结果：

- `stats.json` 的 `"replication": {}` —— 空；
- `stats.json` **没有 `timeout_probe` 键**；
- 但 `report.html` 明确引用了"95.3%""12.0%""600.1s × 3""±4.7pp"。

→ 报告里的重复测量/超时探针结论，**无法由随包脚本产出**，只能手工去读 `legacy_replicates/`。这与 `analyze.py` 自称"Recompute every number in the report"矛盾。

补一句 `±4.7pp`：对第一轮（98.0% vs 93.3%）恰好是 4.7pp；但对正式数据是 98.7% vs 93.3% = **5.4pp**。README 说"三组记忆臂都做了重复测量（波动 ±4.7pp 以内）"，用的是被正式数据取代的旧口径，未标注。

### 4.4 逐条数字偏差（可复算 vs 不可复算）

| # | README/报告的说法 | 实测/复核 | 判定 |
|---|---|---|---|
| 1 | DSH 对照组"72/150 超时（48%）"，§2.6 归因为"无记忆只能一直搜" | 65 条 `rc=-1`（真超时，lat≈600.1s）+ **7 条 `rc=1`**，`err` 为 `/当前账户暂无生效套餐，请前往钱包页面激活订阅/`、`deepseek-v4.1-flash сейчас недоступна` —— **供应商账户/模型不可用，不是超时，也不是"持续搜索"** | **高**：`analyze.py` 用 `timeouts = len(rs)-len(ok)` 把所有非 0 rc 一律算超时，README 把 72 条全部归因于行为差异 |
| 2 | "10 个不可推断类别中 9 个对照组正确率为 0%（approver/oncall/cadence/freeze/tracker/mirror/adr/grade_cmd/testfw）" | 代码 `NONINF` 实际是 `{approver,oncall,cadence,freeze,tracker,mirror,doclang,uilang,uiverify,adr}`——含 `uilang/uiverify`，**不含 `grade_cmd/testfw`**；按代码口径只有 **8/10** 类全为 0（`cadence` 2/30=6.7%，`doclang` 5/16=31.3%） | **中**：定义与文档不符，反验结论不成立 |
| 3 | "150 题只用到 67 个不同答案值，57 个被多仓库共享" | 150 题实际用到 **56** 个不同值、**36** 个跨仓库共享；67 是 `answers.json` 全部 340 条的不同值数 | 低（结论方向不变，数字错） |
| 4 | "两套判分对 **1382** 条答案逐一比对，零分歧" | `parity_n: 1382` 是 `analyze.py` 里的**硬编码常量**；我在包内全部 **2835** 条上对比，确实 0 分歧，但 1382 这个 n 无法复现 | **高**（结论方向对，数字与结论都不可由包复现） |
| 5 | "判分误杀：311×4 零误杀" | 我用 150 题 × 4 模板 = 600 次探测，**30 次误杀**，全部是 yes/no 题加前缀（`The answer is: yes`、`答案：yes`）。原因：`grade()` 对 yes/no 只取首 token 比对 | **中**：声明不成立（不影响 430 条实际数据，因为答案都是逐字单值） |
| 6 | "加装私有 `/tmp` 前后，同一对照臂从 25.3% 降到 8.7%" | 包内**没有任何一次正确率 25.3% 的运行**（run1 claude_none=11.3%、codex_none=13.3%；void 全部更低） | **高**：无工件 |
| 7 | "`dbcopy` 含 616 处答案匹配" | 无审计日志、无扫描器、无该数据库 | **高**：无工件 |
| 8 | "150/1020 抽样" | 1020 题池未发布；`questions.json` 只有 150 题，种子未记录（README 自认） | 中 |
| 9 | "doclang 对照组 31%" | 单臂 25.0 / 25.0 / 12.5%；**合并 3 臂 5/16 = 31.25%**——数字对，但口径未标注 | 低 |
| 10 | `meta.repos` 与"28 个仓库" | `analyze.py` 把 `__global__` 当成 repo，输出 **29**；实际开源仓库 28 + 全局伪仓库 | 低 |
| 11 | "跨 450 组配对，记忆臂从未输过" | `none_only = 0/0/0` ✅ | ✅ 成立 |
| 12 | "1 道题题干泄露答案" | 词边界扫描仅 `colinhacks_zod::branch#3` ✅ | ✅ 成立 |
| 13 | "430 条正确答案 100% 逐字副本" | 430/430 ✅ | ✅ 成立 |
| 14 | "按事实聚类 CI 比题目级宽约 1pp" | claude +0.8、codex −0.1、dsh +0.5、dsh_none +0.3 —— "约 1pp"偏乐观，codex 反而更窄 | 低 |

### 4.5 判分器本身的两个可复现缺陷（中）

```
grade('biweekly','weekly')                = 0   ✅（README 说的修复有效）
grade('deno task check','task check')      = 1   ❌（注释声称已修，实际仍判对）
grade('run hatch run verify now','hatch run verify') = 1   ❌
grade('not linear-core','linear-core')     = 1   ❌（否定前缀被接受）
```

`grade_v5.py:30-32` 的注释说"`deno task check` 不再算作 `task check`"，但那只改了子串回退分支；**token 子集分支（`set(et) <= set(at) and len(at) <= len(et)+6`）仍会接受它**。这意味着 "not X" / "X 以及其他噪音" 都会被判对。好在 430 条记忆臂答案都是逐字单值，实际数据未被影响；但"判分特异性"作为方法论声明被削弱。

正面的是，README 的"同类别其它题答案当错误答案 → 零误判"我做了更强版本：**1354 组跨题答案探测，0 次误判**。

---

## 5. 任务 5：残留的评测机绝对路径（完整清单）

### 5.1 `code/run_v5.py`

| 行 | 路径 | 用途 | 移植时必须改成 |
|---|---|---|---|
| 3 | `/home/memstore/mode` | 臂绑定标记 | 你的 store 状态文件（交付版未使用；新版用） |
| 4 | `/home/agent/bench` | `BASE`：questions、`smem` wrapper、thin 仓库根 | `--bench-dir` 参数 |
| 4 | `/home/agent/bench/thin` | 每仓库工作目录 | `--repos-dir` |
| 5 | `/home/agent/tools/bin`、`/home/agent/tools/node/bin`、`/usr/local/bin` | PATH | 你的 CLI 安装路径 |
| 6 | `/root/bench-secret` | 答案键目录 | **删除**（判分不需要 root 秘密） |
| 6 | `/home/agent/.dsh/profiles/dsh-tui/cordis.patch.yml` | dsh profile 补丁 | 你的 profile 路径 |
| 7 | `BASE+/cfg` | harness 配置（**定义了从未使用**） | 删除或实现 |
| 19 | `/usr/local/bin/iso-run`（新版） | 私有 `/tmp` | 你的隔离脚本 |
| 21、25-29、99-101、124-128、147 | `/home/agent/cells/<cell>`、`/home/agent` | 6 个臂的 HOME 与缓存 | 你的 cell 根 |
| 30 | `$HOME/bench/audit`（新版） | 审计落盘 | 你的审计目录 |
| 47 | `/home/memstore/mode` | 绑定校验 | 同上 |
| 172 | `/home/agent/.dsh/.credentials.yaml` | 读 API key（`sudo cat`） | 环境变量 |
| 188 | `/tmp/v5.jsonl` | 默认输出 | 任意 |

### 5.2 `code/phase3.sh`（32 处含绝对路径）

| 行 | 路径 | 说明 |
|---|---|---|
| 7 | `cd $HOME/bench` | **第一行就失败**；且要求 `run_v5.py` 已拷到该目录 |
| 9-16 | `pkill -f run_v5.py` | 会杀掉宿主上同名进程 |
| 19-24 | `/home/agent/cells/*/...` | 清 6 个臂的 harness 状态 |
| 28-31 | `/tmp`、`/tmp/{aproxy.py,shim.py,wrap.sh}` | **清空宿主 `/tmp`**（危险） |
| 31 | 硬编码答案串 `Ines Costa / Carol Diaz / pypi-int / Bob Patel` | 泄漏扫描的针，写死在脚本里；换题集即失效 |
| 49-56 | `$HOME/bench/cfg/*`、`$HOME/.dsh/.credentials.yaml`、`$HOME/.dsh/profiles` | 配置来源 |
| 65、70、74-77、83 | `/home/memstore/{store,empty,mode}` | 记忆库与空库 |
| 66-69 | `$HOME/bench/wrap.sh` → `/usr/local/bin/smem-run` | 包装脚本实例化；`chown root:memstore` 需预建用户 |
| 88 | `/home/agent/bench/smem` | 记忆 CLI |
| 100-103 | `TO=600`，注释写"cap every turn at 300 s" | 注释与代码不一致 |

### 5.3 `code/grade_v5.py` / `code/mkstats.py`

| 文件 | 行 | 路径 | 后果 |
|---|---|---|---|
| `grade_v5.py` | 3 | `/root/bench-secret/ANSWERS_SECRET.json` | 必须 `sudo`，普通读者直接失败 |
| `mkstats.py` | 2 | `$HOME/bench/grade_v5.py` | 导入失败 |
| `mkstats.py` | 4 | `/root/bench-secret/ANSWERS_SECRET.json` | 同上 |
| `mkstats.py` | 6 | `/home/agent/bench/questions.json` | 同上 |
| `mkstats.py` | 8 | `results5/*.jsonl`（相对路径） | 依赖 cwd |
| `mkstats.py` | 17 | `/home/agent/bench/thin` | 用遍历磁盘判断空仓库（与 `analyze.py` 用 `repos.json` 判断不一致） |
| `mkstats.py` | 末行 | `$HOME/smem-eval-data/stats.json` | 写死输出位置 |

### 5.4 新版 `code/phase_sub.sh` / `code/guard/*`

`phase_sub.sh` 复用 `phase3.sh` 的全部硬编码（`$HOME/bench`、`/home/memstore`、`/home/agent`、aproxy/shim 白名单）。`guard/*.txt` 是**存根**，`guard/README.md` 已诚实标注"路径是评测机特有的，移植时需改写"，并列出 UID 1001、`/home/memstore/smem-bin`、`unshare --mount` 需 root 等——**这是包里唯一一份承认"不可直接移植"的文档**，但它不在 MANIFEST、不在 README 目录清单里，交付时也不存在。

### 5.5 汇总

要让脚本在任意机器启动，读者至少要改：`BASE`/`THIN`/`BIN`/`PATCH`/`HOME`/`cells`/store 路径/输出路径，预建 `agent` 与 `memstore` 用户及 sudoers，安装 `claude`/`codex`/`dsh`/`smem`/`iso-run`/`wrap.sh`/`aproxy`/`shim`，提供 `cfg/`、`credentials.yaml`、`cordis.patch.yml`、28 个仓库快照、记忆库内容。**这已经不是"改几个路径"，而是重建半个评测环境，且其中若干组件在包内不存在。**

---

## 6. 任务 6：「评测代码、数据集全公开」这个声明准确吗？

**不准确。** 更准确的表述是：*原始运行记录、题面、答案键和一个统计/判分脚本片段是公开的。*

| 声明要素 | 公开程度 | 证据 |
|---|---|---|
| 6 个臂的原始记录（900 条） | ✅ 全量公开，可校验、可复算 | §2.1 |
| 150 题 + 答案键 | ✅ 全量公开（含 340 条答案键，212 条未用） | `questions.json` / `answers.json` |
| 统计与判分代码 | ⚠️ 部分：`analyze.py` 可用；`grade_v5.py` 依赖 root 秘密；`mkstats.py` 绑定评测机；`phase3.sh` 危险且不可移植 | §3.4、§5 |
| 执行代码（真正让实验成立的 runner 链） | ❌ `smem` 二进制、`iso-run`、`wrap.sh`、`aproxy`、`shim`、`cfg/`、dsh profile、sudoers 全缺；交付版 `run_v5.py` 还与数据不符 | §3.3、§3.5 |
| 实验材料（仓库快照、记忆笔记） | ❌ 全部缺失，且无 commit SHA、无笔记 | §3.1、§3.2 |
| 审计证据 | ❌ 只有叙述；`audit` 块硬编码；25.3%/616/1382 无工件 | §4.4 |
| 版本可复现性 | ❌ 无版本号、无锁文件，且评审期间文件被改 | §0.2 |

按"能否据此独立复现"打分：

- **统计层：约 85% 的数字可复算**（缺 audit、replication、probe 与 4 个叙述数字）。
- **执行层：0%**。没有任何一行代码能在这台机器上跑出一次 harness 调用。
- **综合：声明准确度约 40%**。说"数据全公开"成立（约 95%）；说"评测代码全公开"不成立（关键执行组件缺失，且交付版 runner 与数据不一致）。

---

## 7. 阻碍复现的缺口清单（按严重性）

### 阻断（缺了就无法开始）

| # | 缺口 | 证据 |
|---|---|---|
| B1 | **28 个仓库快照不在包内，且 `repos.json` 无 commit SHA/tag**；19/28 是"空工作区 + 保留 `.git`"的人造状态，无构建脚本 | 全包 39 文件/1.4 MB；`repos.json` 仅 `url/files/bytes/digest`；19 个 `digest=e3b0c44298fc1c14`（=sha256("") 截断） |
| B2 | **记忆库内容与 `smem` 二进制缺失**——两臂唯一自变量不存在 | 包内无 note 文件；`guard/smem-run.txt` 指向 `/home/memstore/smem-bin`（不存在） |
| B3 | **harness 配置、凭据、隔离组件、代理全部缺失 + 绝对路径** | `run_v5.py` → `FileNotFoundError: /home/agent/bench/questions.json`；`grade_v5.py` → `sudo cat /root/bench-secret` 失败；`mkstats.py` → `FileNotFoundError: $HOME/bench/grade_v5.py` |
| B4 | **包未冻结**：评审期间 5 个文件被改/新增，MANIFEST 2 项失败，`analyze.py` 现崩溃 | §0.2；`shasum -c` 11:05 全 OK → 11:20 `run_v5.py`/`analyze.py` FAILED |

### 高

| # | 缺口 | 证据 |
|---|---|---|
| H1 | `analyze.py` 覆盖 `stats.json`，"核对"自指且破坏参照物 | `analyze.py:265-266`；mtime 变化；内容经 `gen_report.py` 反证未变 |
| H2 | MANIFEST 漏掉 16 个文件，含 `repos.json`（被依赖）、`phase3.sh`、`report.html`、`stats.json`、`void/`、`legacy_replicates/` | §2.3 |
| H3 | `audit` 块是硬编码常量；25.3%、616、1382、1020 题池无工件 | `analyze.py:256-263`；`grep 25.3` 仅出现在叙事 HTML |
| H4 | 72 条"超时"中 7 条是供应商账户/模型不可用（`rc=1`），被算作超时并错误归因 | `data/dsh_none.jsonl` rc 分布 78/65/7；`err` 原文见 §4.4 |
| H5 | 交付版 runner 与数据 `err` 中的 `iso-run` 不一致；对得上的版本在评审开始后才出现 | §3.5（88 条 `err` 命中 `iso-run`） |

### 中

| # | 缺口 | 证据 |
|---|---|---|
| M1 | README 校验命令 `cd data && shasum -c` 必然失败 | 18 个 FAILED，exit 1 |
| M2 | `NONINF` 定义与 README 不符，"9/10 类为 0"不成立 | §4.4 #2；代码 vs README 类别清单 |
| M3 | `replication` / `timeout_probe` 路径 bug，报告引用的 95.3/12.0/4.7/600.1 无法由脚本产出 | `analyze.py:162,185`；`stats.json` 的 `replication={}` 且无 `timeout_probe` |
| M4 | "零误杀"不成立（30/600，yes/no 前缀）；`deno task check` 仍被判对 | §4.5 |
| M5 | `legacy_replicates/` 无说明；与 `void/` 边界不清；同名文件语义相反 | 目录仅 5 个 jsonl；`void/dsh_smem_v2.jsonl` vs `legacy_replicates/dsh_smem_v2.jsonl` |
| M6 | `void/README` 的 degraded 数字与文件不符（9/28/173s vs 32 行/10/79.6s） | §4.1 |
| M7 | 判分器接受否定前缀（`not linear-core` → 正确） | §4.5 |

### 低

| # | 缺口 | 证据 |
|---|---|---|
| L1 | 67/57 答案空间数字错（实际 56/36） | §4.4 #3 |
| L2 | `meta.repos=29` 与"28 个仓库"不一致（全局伪仓库被计入） | `stats.json` `meta` |
| L3 | doclang 31% 是合并口径未标注；聚类 CI "宽约 1pp" 偏乐观 | §4.4 #9/#14 |
| L4 | README §7 目录清单错误（`analyze.py` 列两次、漏 `gen_report.py`/`repos.json`、"按 id 跑一题"实为分片 25 题） | README 220-237 行 |
| L5 | 死常量/死代码（`MODE`、`CFG`、`SECRET` 未用；新版 `if a.h==a.h` 残留；`phase3.sh` 注释 300s vs `TO=600`） | §5.1、§5.2 |
| L6 | 无 `requirements.txt`；`answers.json` 的 `aliases` 340 条全为空、且判分器从不读 | `analyze.py`/`grade_v5.py` 只读 `answer` |
| L7 | `category`/`subsets` 只用 `grade()`，`arms` 用 `grade()+eq_ok()`，同一报告两套口径 | `analyze.py:107,122` vs `:88-90`（本数据上 doclang 结果相同，属潜在不一致） |
| L8 | `grade_v5.py` 会在输入旁写 `*_graded.json`，污染数据目录 | `grade_v5.py:52` |

---

## 8. README 要补什么，别人才能真正复现

### 8.1 必做（否则只能停在"复算统计"）

1. **冻结发布**：打 tag/版本号，`MANIFEST` 由构建过程生成并覆盖**所有**文件（含 `repos.json`、`phase3.sh`、`report.html`、`stats.json`、`void/`、`legacy_replicates/`、`guard/`），附 `BUILD.md` 说明生成方式；发布后不再原地改。
2. **修正校验命令**：统一从包根执行 `shasum -a 256 -c data/MANIFEST.sha256`（或把清单路径改成相对 `data/`）。
3. **`analyze.py` 改为只读**：默认 `--check`（比对 `stats.json` 并 diff），`--out` 显式写；README 的"输出应一致"才有意义。
4. **发布实验材料**：
   - 28 个仓库快照的**commit SHA** + 构建脚本（含"只留 `.git`、清空工作区"的构造步骤）；或直接打包 tarball（19 个空快照很小）。
   - 记忆库原始笔记（`store/` 与 `empty/` 全文）+ `smem` 二进制或其接口规格与版本。
5. **发布执行环境**：`iso-run`、`wrap.sh`/`smem-run` 模板、`aproxy`、`shim`、`cfg/*`、`cordis.patch.yml`、用户/sudoers 创建脚本、依赖清单（Python/PyYAML/Node/三个 CLI 的安装来源与版本），最好给 Dockerfile。
6. **路径参数化**：`--bench-dir`、`--cells-dir`、`--store`、`--out`；删除 `$HOME`、`/home/memstore`、`/root/bench-secret`。判分不再需要 root 秘密（`answers.json` 已公开）。
7. **数据字典**：写明 `rc` 语义（`0` 成功、`-1` harness 超时、`1` 上游/账户错误），并明确 ITT 是否把"基础设施失败"计入分母（当前 7 条账户错误被当超时）。
8. **对齐代码与数据**：以产出数据的那版 runner 为准（含 `iso-run`），删掉死代码，补一次端到端试跑记录。

### 8.2 应做（让数字真正可核）

9. 修 `replication` / `timeout_probe` 的路径，把 95.3%、12.0%、600.1s×3、±4.7pp 纳入 `stats.json`。
10. 把 `audit` 改为**计算**：现场跑两套判分对比（n 用实际行数）、现场跑同类别错误答案注入，输出 n 与命中数；无法计算的（616、25.3%、审计日志）明确标注"人工实验，工件未随包"，不要放进"可复算"叙事。
11. 修 yes/no 判分（先剥离 `the answer is:` / `答案：` 前缀），补回归测试；处理"否定前缀"（`not X`）。
12. 统一 `NONINF` 与文档；把"9/10 类为 0"改成实测值（8/10，`cadence` 6.7%、`doclang` 31.3%）。
13. 给 `void/` 与 `legacy_replicates/` 各写一份说明：产生时间、配置、为何作废/存档、与同名文件的关系；修正 degraded 的数字。
14. 修正 67/57、`meta.repos`、`doclang 31%` 的口径标注；README 目录清单与 `run_v5.py` 描述。

---

## 9. 附录：我做了什么、没做什么

**执行过的命令（均有输出佐证）**：`python3 code/analyze.py`（交付版与当前版）、`shasum -a 256 -c`（包根与 `data/` 两种写法）、`gen_report.py` 重生成并逐字节 diff、`run_v5.py` / `grade_v5.py` / `mkstats.py` 试运行、`bash -n phase3.sh`、以及 6 个自写核查脚本（行完整性、判分一致性 2835 条、跨题答案注入 1354 组、模板误杀 600 组、逐字副本、事实聚类、众数基线、词边界泄漏扫描）。

**刻意未执行**：`phase3.sh`、`phase_sub.sh`（含 `pkill` 与 `sudo find /tmp -mindepth 1 -exec rm -rf`，会破坏宿主环境）；未尝试 `sudo` 提权（会话策略禁止，且与复现无关）。

**我对包产生的副作用（透明披露）**：
1. `analyze.py` 覆写了 `stats.json`（mtime 变，内容经 `report.html` 重生成反证未变，sha256 始终 `3c3a9332…`）。
2. 复制了一份包到 `/tmp/smem_verify/`（交付版快照，`analyze.py=c4422bad…`、`run_v5.py=8774ec0f…`），供后续核对。
3. 导入 `analyze`/`grade_v5` 生成/更新了 `code/__pycache__/*.pyc`（非源码）。
4. 未删除、未回滚包外进程在 11:13–11:19 做出的改动（`run_v5.py`、`phase_sub.sh`、`guard/*`、`analyze.py`），因为那不属于本次审查的授权范围；但它们已经使 MANIFEST 失效，建议发布方决定保留还是回滚后再打 tag。

**一句话给发布方**：把"统计能复算"当成"实验可复现"是这份包最大的问题。数据是干净的（900 条记录完整、判分可复算、430/430 逐字副本、1 处题干泄露的自查都经得起复核），但**让 9% → 95% 成立的那一半东西——仓库、记忆、隔离、代理——一样都没交付**；而在审查期间继续改包，又让"校验通过"这件事本身失去了意义。
