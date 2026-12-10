# 第二轮文档真实性审计（DOCUMENTATION TRUTHFULNESS）

审计对象：`README.md`、`report.html`、`stats.json`、`review/*.md`、`corpus/README.md`、`code/guard/README.md`、`code/*.py|sh`，以及 `data/*.jsonl`、`data/interleaved/*.jsonl`。

**审计基线**：评审期间该包被**持续修改**（我观察到 12 个以上版本；README 最后改动 14:34，report 14:42，`corpus/` 与 `evidence/` 也是新加的）。本报告结论对应下表快照；若再审时发现某条已不成立，请优先相信文件本身并核对哈希。

| 文件 | sha256（前 16 位） | mtime |
|---|---|---|
| `README.md` | `65b314a73ad4e5c8` | 14:34:51 |
| `report.html` | `245c7283afdcedd9` | 14:42:35 |
| `stats.json` | `384ce3104bf367c6` | 13:14:01 |
| `code/guard/README.md` | `ace932ea44a28d2b` | 12:39:04 |
| `corpus/README.md` | — | 13:35:08 |

方法：不采信任何自述。把包复制到 `/tmp` 后重跑 `code/analyze.py`，与 `stats.json` 逐字节 diff；独立脚本重算全部数字；`grade_v5.py --selftest`；`compare_runs.py`；第 8 节逐条执行；两份 MANIFEST 校验；对着代码核对每条“已修好”。

---

## 结论

**需修正**。

数据层完全干净：`analyze.py` 重跑与 `stats.json` **逐字节一致**；6 臂正确率、Wilson/Newcombe 区间、交错轮、配对计数、43.3%、10 道六臂全对、3735 行判分零分歧、`compare_runs.py` 的 6 个 p 值，全部能从包内文件复现。

评审期间作者**边审边改**（我观察到 10 个以上版本），README 侧几乎逐条采纳并留下“修订说明”：25.3%、35/38、“全部 15 条”、p 值、34→36、“两臂未交错”、“超时不是差异来源”、`--cell/--ids`、判分双实现、`426→428`——这是少见的高质量响应。`44,525` 也补上了口径解释（含 `.git` 与依赖目录），报告把 v2 改成“实际启用两项、`/dev/shm` 与 `/run` 留给下一轮”。

剩余问题按严重度排列（详见第二节）：

1. **三处会误导读者的口径**：报告“答案键不可猜…世界知识无法命中”（与自己 43.3%、35/38 替换后的新表冲突）；`103/150`（实算 79/150）；README 新表把“答对但非送分题”写成“**真正只有它答对**”，而严格独得实测 **0/0/0**（见 F15）。
2. **两处“引用或依赖了包内不存在的东西”**：报告复现段列 `gen_report.py`（`code/` 下没有）；报告称“私有 `/tmp` 在销毁前落盘（DSH 因此首次有了审计转录）”，而 `run_v5.py` 从不设置 `iso-run.v2.sh` 所需的 `SMEM_TMP_CAPTURE`，包内也没有任何 DSH 审计转录。
3. **一批“无工件常量”**：`232 次`、`103 条`、`372 份`、`616 处`、`1261 个文件` 仍无日志；`44,525` 已附 9 条 `clean` 日志（部分闭合，但 `thin.sha256` 与 `seal` 步骤仍不可核）。README 因此仍把审计层写作“**可复核**”，比实际强一档。

> 严重度说明：本轮**没有 blocking**，7 条 major、8 条 minor（共 15 条）。上一版的两条 blocking（`44,525` 无口径、报告把 v2 整体写成已生效）已分别由“含 `.git` 与依赖”的解释 + `evidence/` 9 条 clean 日志、以及“只启用两项、`/dev/shm` 与 `/run` 留给下一轮”的限定解决。

---

## 一、本轮已修好（不要再改回去）

README 侧以下各条已改正，且大多带“修订说明”，可直接保留：

| 原问题 | 当前文本 | 独立复核 |
|---|---|---|
| p 值 9.4e-38 / 3.7e-40 / 7.3e-40 | 2.4e-38 / 1.2e-38 / 1.8e-40 | 与 `stats.paired` 一致 |
| “34 个被多个仓库共享” | 36 | 复算 36 |
| “435 条全部逐字副本” | 430（98.9%）+ 5 条 `uiverify` 改写 + “关闭等价规则后是 430” | 435/430/5 精确复现 |
| “按答案值聚类”宣称做了 | 承认仅见 `review/statistics.md` | 代码确实没有 |
| “配对差值 CI” | “两臂比例差 95% CI（Newcombe）” | 与 `effect_ci` 一致 |
| “全部 15 条错题都落在先验压过记忆” | 拆成 9+2+3+（免责 0），并写明“早先是 else 桶的定义使然” | 与 `stats.failure_modes` 一致；9/2/0 = 11、0/0/1 = 1、3/0/0 = 3 |
| “25.3% → 8.7%” | 删除，改为“方向确定、幅度未测定”并写修订说明 | 包内确无 25.3% |
| “总 35/38 全中” | 删除并留修订说明，改为“10 道六臂全对 + 一张拆解表” | 10 道六臂全对已复算一致；但新表列名“真正只有它答对”不成立，见 **F15** |
| “两臂未交错”与“已交错”并存 | §7 表保留历史局限，编号列表改为“两臂交替已补做” | 一致 |
| “超时不是成绩差异的来源” | 改为“不影响跨轮比较，但对两臂差距有贡献（DSH +8.6pp）” | 这是本轮最重要的正确化 |
| “p 全大于 0.29”“与首轮对比” | 改为“与加固后顺序轮对比…最小 0.289”，并给 `compare_runs.py` | 脚本可跑，6 个 p 值与文中一致 |
| 复现命令 `--cell/--ids` | `--h claude --cond smem --ids-file ids.txt --out out.jsonl` | 参数合法 |
| “不再硬编码路径” | “默认值仍是评测机路径，需覆盖” | 属实 |
| 执行层“部分可复现” | 改为“**不可完整复现**”并逐项列出三项缺失 | 属实 |
| 判分双实现漂移 | `grade_v5.py` 直接 `import analyze`，`--selftest` | 实测 0 failure |
| “426 个文件” | 现在写 **402 个文件，其中 370 个 Markdown 笔记是自变量**（并把 `.git` 移出） | 复算 `find corpus -type f` = **402**、`*.md` = **370**；`corpus/MANIFEST.sha256` 401 条可校验 |
| “对照组始终 ≤11%” | 改为“≤12%（最高 Codex 11.3%）” | 属实 |

---

## 二、仍然存在的问题（Findings）

> **blocking** = 发布前必须改；**major** = 数字/结论有实质偏差；**minor** = 精度或指针瑕疵。

### F1 · minor · `44,525` 现已附日志佐证（9 条 clean），但清单本体仍未发布、block00 无有效记录
- **原文**（README.md:284）：“第二轮开跑前用 `repo-guard seal` 置只读（实测全树 0 个可写文件），并在每块结束时用 **44,525 个文件**的清单 `verify`。**可复核的证据**：`evidence/chain_interleaved.log` 与 `…log.abort_date` 两份日志共记录 **9 条 `repo tree: clean`**（block01–09）；block00 的校验记录在轮次重启时被覆盖，无留存证据。”
- **核对（这一版新增了 `evidence/`，说法基本成立）**：
  - `grep -c "repo tree: clean"` → `chain_interleaved.log` **7** 条（block03–09）、`chain_interleaved.log.abort_date` **2** 条（block01、block02），合计 **9** 条，与“block01–09”**完全吻合**；
  - 三份日志中 `repo tree: CHANGED` 出现 **0** 次；
  - `evidence/README.md` 已明确“block00 唯一 clean 属作废轮次”“清单未随包发布，无法重算哈希”“日志是链路脚本自述证据而非独立审计”——**披露到位**。
- **日志里没有“seal”这一步**：三份日志只有 `repo tree: clean`（`repo-guard verify` 的输出），`grep -in "seal|writable|chmod"` 命中 **0**。“实测全树 0 个可写文件”与“开跑前置只读”仍只是自述。
- **仍不可核的部分**：`44,525` 这个数字本身无工件（`thin.sha256` 未随包，`repos.json` 的 16,648 是源码口径；报告已解释差异来自 `.git` 与依赖目录）；`evidence/README.md` 说 block00 的 clean“在此（abort40）”，而 README §7 说“无留存证据”——两处对同一记录的描述不一致（前者把作废轮次也算作记录）。
- **改法**：统一 block00 的表述（“仅作废轮次有一条 clean，有效轮次无记录”）；若可脱敏，附 `thin.sha256` 前 100 行或它的 `wc -l` 与总字节数，数字即可闭合。

### F2 · major · 报告称“私有 `/tmp` 在销毁前落盘（DSH 因此首次有了审计转录）”，包内无对应接线与产物
- **原文**（report.html:219）：“这一轮换了调度（按块交错），并实际启用了 v2 防护中的两项：**私有 `/tmp` 在销毁前落盘（DSH 因此首次有了审计转录）**、仓库快照置只读并用 44,525 个文件的清单逐块校验…”
- **核对**：落盘依赖 `iso-run.v2.sh` 的 `SMEM_TMP_CAPTURE`：
  ```sh
  if [ -n "$SMEM_TMP_CAPTURE" ]; then mkdir -p "$SMEM_TMP_CAPTURE"; cp -a /tmp/. "$SMEM_TMP_CAPTURE"/; fi
  ```
  而 `run_v5.py` **从不设置** 这个变量（全文只有 `PRIVATE_TMP`、`AUDIT`，`grep -c SMEM_TMP_CAPTURE code/run_v5.py` = 0）。`interleave_chain.sh` 也没有。若第二轮真的用了“不含 `/run` 的 v2 版本”，那么“落盘”也没有接上。
- **产物**：包内没有任何 DSH 审计转录（`data/` 只有 6 臂 jsonl；`code/guard/` 只有脚本）。README:365 反而写着“DSH 臂第一轮无审计痕迹…首轮数据无法补救”，与“第二轮首次有了审计转录”并存却拿不出文件。
- **保留意见**：若评测机上安装的 `/usr/local/bin/iso-run` 是“默认就落盘”的改版（变量在脚本内自设），这句话可能为真——但**包内无法证明**，且 `code/guard/iso-run.v2.sh` 的原样收录版仍要求外部环境变量。
- **改法**：要么附一份 DSH 审计转录（或它的 sha256 清单），要么把话收回到“v2 已具备落盘能力，本轮未开启”。同时把 `SMEM_TMP_CAPTURE` 的设置写进 `run_v5.py` 或 `interleave_chain.sh`，否则包内脚本无法重现这句话。
- **已修好的部分**：报告已明确“`/dev/shm` 与 `/run` 的隔离…留给下一轮”，`code/guard/README.md:10` 也改为“第二轮使用（`/run` 隔离为评审后补加）”——这两条不再矛盾。

### F3 · major · 报告的数字类问题已基本改完，剩 3 处指针/口径
- 已修（13:00 之后）：`+0.6 ~ +2.0pp`（原 +0.7）、`3735 行`（原 1382）、`3.7–6.6%`（原 3.7–5.9）、`435 条中 430 条`（原“430 条…100%”）。
- 仍存：
  | 报告原文 | 位置 | 实际 |
  |---|---|---|
  | “**答案键不可猜**…世界知识无法命中” | report.html:401 | 见 F4 |
  | “28 个值（覆盖 **103/150** 题）” | report.html:417 | 实覆盖 **79/150**，见 F5 |
  | “`gen_report.py`（生成本报告）” | report.html:427 | `code/` 下无此文件，见 F12 |

### F4 · major · 报告“答案键不可猜…世界知识无法命中”与自己的数据冲突
- **原文**（report.html:401）：“**答案键不可猜**：所有答案是编造的、违反常识的值，**世界知识无法命中**。”
- **实际**：同一份报告给出“全答每类众数 **43.3%**”；README:131 写 `genfiles` 对照组靠先验能中 50–64%；报告自己新增的“10 道六臂全对”也说明有一批题世界知识即可命中。正确表述是“刻意反常识、世界知识**大多**落空”，不是“无法命中”。

### F5 · major · “28 个值覆盖 103/150 题”算不出来（报告与 `guard/README.md` 仍在用）
- **原文**（report.html:417；`code/guard/README.md:24`）。
- **复算**：按文档自述规则（`len>=8` 且含数字/连字符/斜杠/大写，排除 `GENERIC`）得到 **28** 个值，但只覆盖 **79/150** 题；不排除 `GENERIC` 是 30 个值、85 题。任意 28 个值能覆盖的上限是 **109/150**。**28 与 103 不可能来自同一条规则**（命令 C7）。
- **注**：README 已把这条从 §7 表删除，报告与 `guard/README.md` 仍保留——新的文档间不一致。

### F6 · major · “判分特异性 103 条零误判”与可复现实验（1354 次注入）对不上
- **原文**（README:186；report.html:303）：“用同类别其它题的答案当错误答案灌入 | **103 条**零误判通过”。
- **复算**：我按“同类别其它题的答案”注入，去重后是 **1354** 次、**0** 次误收；包内 `review/grader.md:67` 也记 1354。103 既不是注入次数，也不是覆盖题数，包内也没有产生 103 的实验记录。结论（零误判）成立且可复核，**数字应改为 1354**（或写明 103 的取样口径）。

### F7 · major · `232 次文件系统调用` 仍无工件，且“公平基线与“偏悲观”两处结论相反
- **原文**（README:36）：“实测对照组并不遵守（**60 题里 232 次**文件系统调用），它搜了但搜不到，因此仍是**公平基线**。”
- **原文**（report.html:174/286）：“本轮**对照组被禁止搜索文件系统**，所以这组的无记忆基线**偏悲观**。”
- **实际**：包内没有逐题调用计数、trace 或审计日志支持 232/60。同一事实在 README 得出“公平”、在报告得出“偏悲观”，两处结论相反。
- **改法**：统一为“未逐题记录是否遵守，无法区分‘搜了没搜到’与‘按指令没搜’”，并把 232 标为“机器上有记录、未随包发布”。

### F8 · minor · `372 份转录` / `616 处` / `1261 个文件` 仍无工件，而审计层宣称“可复核”
- **原文**：README:192（372 份）、194（616 处）、242（1261 个）；report.html:302/303。
- **实际**：包内没有这些实验的日志或输出；`data/MANIFEST.sha256` 现有 51 项（数据文件 + `questions.json` + `answers.json` + `repos.json` + `code/*` + `guard/*` + 新增的 `evidence/*`），但仍不含 `stats.json` 与 `report.html`。README:434 仍把审计层写成“**可复核**”——实际只能复核**规则**，不能复核这些计数。要么附日志，要么把“可复核”降级为“规则可审”。

### F9 · minor · “规则对两臂一致，不会偏袒任一方”与上一句自相矛盾
- **原文**（README:212）：“修正后三个记忆臂各 +2 / +1 / +2，对照组 +0 / +1 / +0。规则对两臂一致，不会偏袒任一方。”
- **实际**：规则文本对称，但**效果**是记忆臂 +5、对照组 +1，净效应把提升拉大约 4 题（约 2.7pp）。应写“规则文本对两臂一致；实测净收益偏向记忆臂 +4 题”。

### F10 · minor · “记忆臂稳定（+0.6～+2.0pp）”回避了包内唯一一次记忆臂重跑的 −5.3pp
- **原文**（README:152）。
- **实际**：`stats.replication` 给出三个记忆臂独立重跑：Claude **94.7**、Codex **94.0**、DSH **96.0**；与正式臂 92.7 / 99.3 / 98.0 相比，**Codex 低 5.3pp**、Claude 高 2.0、DSH 低 2.0。该句只比了 run1 与正式臂。数据在包里，正文一字未提。

### F11 · minor · `moment` 现实中用的是 QUnit，不是 Jest
- **原文**（README:334；report.html:389）：“记忆说 moment 用 go test，模型答 QUnit，而 moment 现实中确实用 **Jest**。”
- **实际**：moment.js 的 `package.json` devDependencies 含 `qunit`、`node-qunit`（[moment/moment package.json](https://github.com/moment/moment/blob/18aba135/package.json)）；包内 `review/datascience.md:196` 也写“moment 用 QUnit”。模型答 QUnit 才是对的。这一节正要论证“先验对、记忆错”，把真实答案写反会削弱论证。

### F12 · minor · 报告“复现”段引用不存在的 `gen_report.py`，且“数据”仍只写 6 个 jsonl
- **原文**（report.html:427）：“**复算**：`analyze.py`…、**`gen_report.py`（生成本报告）**、`compare_runs.py`”；下一行“数据：6 个 `.jsonl` 原始记录”。
- **实际**：`code/` 下**没有** `gen_report.py`（`ls code/` 只有 `analyze.py`、`compare_runs.py`、`grade_v5.py`、`mkstats.py`、`run_v5.py`、三个 `.sh` 与 `guard/`）。读者按这一行去重生成报告会直接失败。
- `phase3.sh` / `mkstats.py` 已被正确降级到“存档（不可直接跑）”，`analyze.py` 也已列为唯一统计生成器——这两处已修好。
- 仍缺：`data/interleaved/`（900 行）是交错轮全部数字的来源，“6 个 jsonl”不含它。

### F13 · minor · 脱敏“全部替换为 sk-REDACTED”与实际不符（57 处是对的）
- **原文**（README:278）：“开源前**已全部替换为 `sk-REDACTED`**（现存 **57 处**标记：第一轮 1 处、交错轮 56 处）。”
- **实际**：`NEW_API_API_KEY=` 共 **297** 次。**241** 次是 `NEW_API_API_KEY=REDACTED`（不带 `sk-`；`data/dsh_none.jsonl` 65、`run1/dsh_none.jsonl` 29、`void/dsh_none_v2.jsonl` 82、`void/dsh_smem_v2.jsonl` 62、`legacy_replicates/dsh_none_retry_probe.jsonl` 3）；**56** 次是 `NEW_API_API_KEY=sk-REDACTED`（全在 `data/interleaved/dsh_none.jsonl`）。
- **第 57 处是另一回事**：`data/codex_none.jsonl:67` 的 `err` 有 `/home/memstore/empty/projects/pallets-flask-REDACTED`——**项目 scope 名被误替换**（同 scope 在 `data/dsh_none.jsonl` 是 `pallets-flask-954e2b06`；该行模型原话是“0 entries… searches return nothing”，与密钥无关）。产生这次替换的代码不在包内：`run_v5.py:226` 的 `_re_key = sk-[A-Za-z0-9_-]{16,}` 匹配不到 `pallets-flask-954e2b06`。
- **好消息**：全包扫描 `sk-[A-Za-z0-9_-]{16,}` 已无真实密钥残留（命令 C8）。

### F14 · minor · `corpus/README.md` 的“≈4.4 条/仓库”仍算错
- **原文**（`corpus/README.md:59`）：“128 个事实 / 28 个仓库 **≈ 4.4 条/仓库**”。
- **实际**：128/28 = **4.57**；4.4 是 128/**29**（把 global 当成第 29 个仓库）。文件数已从 426 改为 428（README:374 与 `corpus/README.md:3` 一致），这一条没跟上。

### F15 · major · 新表“真正只有它答对 3/7/4”与实测不符——真实值是 **0**
- **原文**（README.md 表格 + 正文）：
  | 臂 | 答对 | 其中「六臂全对」的送分题 | 真正只有它答对 |
  |---|---|---|---|
  | Claude 对照 | 13 | 10 | **3** |
  | Codex 对照 | 17 | 10 | **7** |
  | DSH 对照 | 14 | 10 | **4** |
  正文：“扣掉之后，真正的「问到了它本来就会的事实」只有 3/7/4 题。”
- **实际**：3/7/4 是“答对但不属于那 10 道送分题”的数量，**不是**“只有它答对”。按后者统计，三个对照臂**全部为 0**：
  - `claude_none` 的 13 道答对题，每一道都至少还有一个臂答对；
  - `codex_none` 的 17 道、`dsh_none` 的 14 道同理；
  - “严格独得”（其余五臂全错）= 13−13 / 17−17 / 14−14 = **0 / 0 / 0**。
- **原因**：10 道送分题之外的 3/7/4 道，是“有记忆臂也答错、但至少另一个对照臂或另一记忆臂答对”的题；把它们叫作“只有它答对”会把“非送分”误读成“独有”。
- **改法**：列名改为“**答对但非送分题**”，或把数值改成真实的“严格独得 = 0/0/0”。若想表达“对照组在反常识题上靠自己答对的题数”，3/7/4 是合适的量，但必须换掉“只有它答对”这个措辞。
- **证据**：命令 C5b。

---

## 三、文档间矛盾（当前快照）

| # | 文档 A | 文档 B / 事实 | 结论 |
|---|---|---|---|
| 1 | report.html:219 “私有 `/tmp` 在销毁前落盘（DSH 因此首次有了审计转录）” | `run_v5.py` 不设 `SMEM_TMP_CAPTURE`；包内无 DSH 转录 | 无法复核（见 F2） |
| 2 | README:284 / report.html:219 “44,525 个文件的清单” | `repos.json` 合计 16,648（源码口径） | 口径已解释，但清单未随包（见 F1） |
| 3 | report.html:401 “世界知识无法命中” | report.html:371 “众数基线 43.3%”；README:131 “genfiles 50–64%” | 自相矛盾（见 F4） |
| 4 | report.html:417 / `guard/README.md:24` “28 个值覆盖 103/150 题” | README §7 已删此条；实算 79/150 | 数字错（见 F5） |
| 5 | report.html:427 “`gen_report.py`（生成本报告）” | `code/` 无此文件 | 不可执行（见 F12） |
| 6 | README:36 “对照组不遵守、仍是公平基线” | report.html:174/286 “被禁止搜索、基线偏悲观” | 结论相反且都缺证据（见 F7） |
| 7 | README:334 “moment 现实中确实用 Jest” | `review/datascience.md:196` “moment 用 QUnit” | 事实错（见 F11） |
| 8 | README:186 “103 条零误判” | `review/grader.md:67` 与实算“1354 次注入、0 误收” | 数字对不上（见 F6） |
| 9 | README:434 “审计层…**可复核**” | 616/372/232/44,525 均无工件 | 措辞过强（见 F8） |
| 10 | README:212 “规则对两臂一致，不会偏袒任一方” | 上一句自陈 +5 vs +1 | 效果不对称（见 F9） |

> 说明：上一版列出的 20.7% vs 21.3%、72 条 vs 65+7、1382 vs 3735、3.7–5.9、报告“没有一个反例”等矛盾，**在当前快照中均已消失**，不再列入。

## 四、复现检查（按第 8 节逐条执行）

1. **`shasum -a 256 -c data/MANIFEST.sha256`（包根）** — ✅ **51/51 OK**。
2. **`python3 code/analyze.py`** — ✅ 可运行，输出 `92.7 / 99.3 / 98.0 vs 8.7 / 11.3 / 9.3`；临时副本运行结果与 `stats.json` **逐字节一致**（本次唯一差异：副本多写 `empty_answer_rows_interleaved`，说明 author 仍在改脚本但未同步 `stats.json`）。
   - ⚠️ 但它**无条件覆写 `stats.json`**，而 `stats.json` 与 `report.html` 都**不在 MANIFEST 内**（51 项已含 `evidence/*`，仍不含这两个）。读者一执行，被比对的参照物即被替换且无法校验。README:382“只读包内文件即可复现全部数字”与这条不符。建议加 `--check` / `--out`。
   - ⚠️ “复现**全部**数字”仍不成立：`372 / 103 / 616 / 232 / 44,525 / 1261` 都不来自 `analyze.py`。
3. **`python3 code/run_v5.py --h claude --cond smem --ids-file ids.txt --out out.jsonl`** — ✅ 参数合法。
   - ❌ 仍需：root 安装的 `iso-run`、`smem-run`、`smem` 二进制、28 个仓库快照、`cfg/`、凭据。这些全部不在包内——README:431 已如实写“**不可完整复现**”并列出三项缺失，这是正确的一步。
   - ❌ 环境变量表仍漏 `SMEM_EVAL_BIN`、`SMEM_EVAL_PATCH`、`SMEM_EVAL_MODE`；`SMEM_EVAL_AUDIT` 默认值仍是 `$HOME/bench/audit`。
4. **`python3 code/compare_runs.py data data/interleaved`** — ✅ 新增且可跑，输出 6 臂两轮正确率、差值、McNemar p、超时数；与 README 的 0.75 / 0.62 / 0.29 / 1 / 1 / 0.62 完全一致。
5. **`python3 code/grade_v5.py --selftest`** — ✅ `selftest: 0 failure(s)`；`grade_v5.py` 已直接 `import analyze`，双实现漂移风险结构性消除。
6. **“审计层 可复核”** — ❌ 只能复核**规则**：`run_v5.py:65` 的 `answers_on_disk()` 确实实现了“只扫可作针的答案值 + fail-closed”，`guard/README.md:14` 也已改为“第二轮已使用（`run_v5.py` 内的 `answers_on_disk`）”——这条现在成立。但不能复核的是**计数**：第 4 节的 `372 / 616 / 232 / 44,525 / 1261` 都没有日志或清单随包；而 `leakscan.py`（含笔记文件名/索引行两类新针）本身标“下一轮使用”，与 `run_v5.py` 里的实现不是同一份。
7. **目录树不完整** — ❌ 缺 `data/interleaved/`（900 行），也没有说明 `report.html` 如何生成（`gen_report.py` 已不在包内）。
8. **`corpus/README.md` 安装步骤** — ❌ `smem` 二进制不在包内、无安装说明；`smem index --project/--global` 参数无法验证；`export SMEM_HOME=...` 与 `guard/README.md`“包装脚本内硬编码、覆盖无效”冲突。

---

## 五、§7 漏报的局限（包内别处已写）

1. **语料是照答案键反写的**：O(1) 检索、笔记永远正确、仅 128 个事实、无干扰项/同义表述。`corpus/README.md:41` 已明说“根据 150 道题的答案键编写，一题一条事实”，报告也写了；§7 只提“过期笔记的处理”，未提检索复杂度与干扰项缺失。
2. **网络未隔离**：`guard/README.md:49`“`iso-run` 不隔离网络…本轮评测机的 agent 无外网出口”。§7 未列。
3. **封存来源是 agent 可写的 HOME**：`run_v5.py` 的 `seal_audit()` 从 `/home/agent/cells/<cell>/...` 事后 `sudo cat` 拷出，`except Exception: pass`，没有“应有 N 条实得 0 条”的断言——“封存成功”与“agent 主动删掉”在数据上不可区分（`review/security.md:201-208`）。README §5 却写“写入 agent 不可达目录”。
4. **PID/IPC/抽象 socket/userns 未隔离**（`review/security.md:172-175`）：`unshare --mount` 只隔离挂载。
5. **有效样本 17.9% 受类别选择偏差污染**：14 条正确里 9 条来自 `genfiles`，剔除后 5/64 = **7.8%**（`review/statistics.md:138-150`）。§7 只报 17.9%。
6. **无逐题时间戳**，因此“段内检验无漂移（8/8/10%）”无法用发布数据复现（`review/statistics.md:154-160`），而 §7 表把它当已验证事实。
7. **抽样分层但非比例**：`approver` 1.62×、`mirror` 1.38× 过采样，两类恰是对照组 0% 的类别（`review/statistics.md:102-112`）。§7 只写“分层抽样”。
8. **“有源码”桶被 axios（1 文件，5 题）/gin（2 文件，5 题）稀释**：52 题里有 10 题来自这两个近空仓库（`review/pr_review.md` P1-3）。§7 只写“19/28 空仓库”。
9. **判分器仍接受错序/前缀子命令**：`grade('check task','task check')=1`、`grade('check-verify','verify')=1`、`grade('bi-weekly','weekly')=1`（本地复现一致；`review/grader.md:87-101`）。§4.3 只提 `biweekly` 被词边界修掉。
10. **答案值聚类缺位的后果未量化**：`review/statistics.md:37-51` 补算发现对照组按答案值聚类的 CI 会从 ~10pp 拉到 ~20pp；README:23 已承认未做，但 §7 未列。
11. **`uiverify` 答案键只收一种措辞**（`verify source first`），`Verify the source.` 需靠 `eq_ok` 才判对——这是答案键过窄，应作为答案键设计局限列出。

---

## 六、特别扎实、不要动的声明（已逐条复核）

1. **150 题主表**：13/17/14 与 139/149/147；92.7 / 99.3 / 98.0 vs 8.7 / 11.3 / 9.3；Wilson [87.3,95.9]/[96.3,99.9]/[94.3,99.3] 与 [5.1,14.3]/[7.2,17.4]/[5.6,15.1]；效应 CI [+76.3,+88.8]/[+81.2,+92.2]/[+81.8,+92.6]。`analyze.py` 重跑逐字节一致。
2. **147 题正式口径**：11/136、14/146、12/144 → 7.5/92.5、9.5/99.3、8.2/98.0，提升 +85.0/+89.8/+89.8。
3. **交错轮**：91.3 / 98.0 / 95.3 vs 10.0 / 11.3 / 10.0，+83.0/+87.8/+85.7；配对 122/130/128，对照独对 **0**（与 README 表格一致）。
4. **配对检验**：126/0、133/1、133/0，p 2.4e-38 / 1.2e-38 / 1.8e-40；“450 组配对里 1 个反例”诚实且准确。
5. **错题解剖**（新版）：9/2/0、0/0/1、3/0/0、免责 0/0/0，合计 15；“12 条不肯用、2 条抄不完整、1 条拒答”与 `stats.failure_modes` 一致。三行之和 11/1/3 也对。
6. **逐字副本**：435 中 430 条归一后逐字相同、5 条 `uiverify` 改写、关闭 `eq_ok` 后 430；交错轮 427/421 = 98.59%。
7. **结构统计**：128 个唯一事实；21 个被问 2–3 次；56 个答案值；36 个跨仓库；`genfiles` 9/14 为 `no`；众数基线 **65/150 = 43.3%**；**10 道六臂全对**（复算一致）；注意“严格独得”实为 0/0/0，见 F15。
8. **污染题**：3 道及“剔除后各臂变化 ≤0.6pp”（`stats.sensitivity` 最大 0.6）。
9. **DSH 失败结构**：65 `timeout` + 7 `other_error`；65 中 28 条 `err` 含 `timed out`，其余因截断（754–757 字符）丢失标记；Claude 23 条 `timeout` 全部含 `timed out`；交错轮 56 条中 29 条保留标记。
10. **判分**：3735 行 `analyze` vs `grade_v5` **0 分歧**；合并后 `--selftest` 0 failure；1354 次同类别注入 **0 次误收**（我独立复现）。
11. **两臂提示词逐字相同**：`prompt_for(cond)` 不读 `cond`。
12. **完整性**：`data/MANIFEST.sha256` **51/51 OK**（已含 `evidence/*`）；`corpus/MANIFEST.sha256` **401/401 OK**（`corpus/` 现 402 文件、370 个 `.md`）。
13. **诚实披露**：§6.4“本评测在奖励盲从错误笔记”、§4.3c 跨臂写入事故、§4.3d 扫描器误报（`2026-11-30` 确为 4 道 freeze 题的答案值）、§7“该密钥应视为已泄露并轮换”、`data/void/` 保留 56.7% 作废记录、`review/` 全文公开、执行层“不可完整复现”并逐项列出缺失、三处“修订说明”自曝旧错——这些是同类评测里少见的自曝，修订时不要弱化。

---

## 附：复算命令（包根执行）

```sh
# C1 主统计：临时副本重跑，避免覆写原件
cp -R . /tmp/smem_audit && (cd /tmp/smem_audit && python3 code/analyze.py)
diff stats.json /tmp/smem_audit/stats.json          # 空输出

# C2 跨轮对比（作者新增，直接可跑）
python3 code/compare_runs.py data data/interleaved

# C3 判分自检（生产版与复算版已合并）
python3 code/grade_v5.py --selftest                 # selftest: 0 failure(s)

# C4 逐字副本（README:298）
python3 - <<'EOF'
import json,sys,re; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json'))
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[`*_"\'.,!?;:：。，！？；：、]+','',str(s).strip().lower())).strip()
for tag,path in (('full','data/%s_smem.jsonl'),('inter','data/interleaved/%s_smem.jsonl')):
    t=e=q=0
    for h in ['claude','codex','dsh']:
        for l in open(path%h):
            r=json.loads(l); k=str(key[r['fid']]['answer'])
            if r['rc']==0 and (A.grade(r['answer'],k) or A.eq_ok(r['answer'],k)):
                t+=1; e+=norm(r['answer'])==norm(k); q+=A.eq_ok(r['answer'],k) and norm(r['answer'])!=norm(k)
    print(tag,t,e,q)                                  # full 435 430 5 / inter 427 421 6
EOF

# C5 十道六臂全对 + 对照真正独得
python3 - <<'EOF'
import json,sys; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json'))
def load(p): return [json.loads(l) for l in open(p) if l.strip()]
def ok(r): return r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer']))
arms={f'{h}_{c}':{r['id']:ok(r) for r in load(f'data/{h}_{c}.jsonl')} for h in ['claude','codex','dsh'] for c in ['smem','none']}
ids=list(arms['claude_smem']); allc={i for i in ids if all(arms[a][i] for a in arms)}
print(len(allc))                                     # 10
for c in ['claude_none','codex_none','dsh_none']:
    print(c, sum(arms[c].values()), len({i for i in ids if arms[c][i]} & allc))   # 13 10 / 17 10 / 14 10
EOF


# C5b “只有它答对”严格口径（真实值 0/0/0）
python3 - <<'EOF'
import json,sys; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json'))
def load(p): return [json.loads(l) for l in open(p) if l.strip()]
def ok(r): return r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer']))
arms={f'{h}_{c}':{r['id']:ok(r) for r in load(f'data/{h}_{c}.jsonl')} for h in ['claude','codex','dsh'] for c in ['smem','none']}
ids=list(arms['claude_smem']); allc={i for i in ids if all(arms[a][i] for a in arms)}
for c in ['claude_none','codex_none','dsh_none']:
    corr={i for i in ids if arms[c][i]}
    others=set().union(*[{i for i in ids if arms[o][i]} for o in arms if o!=c])
    print(c,'correct',len(corr),'non-gift',len(corr-allc),'strictly-unique',len(corr-others))
EOF

# C6 判分特异性（真实注入规模）
python3 - <<'EOF'
import json,sys; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json')); qs=json.load(open('data/questions.json'))
import collections, re
cats=collections.defaultdict(list)
for q in qs: cats[q['cat']].append(q['fid'])
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[`*_"\'.,!?;:：。，！？；：、]+','',str(s).strip().lower())).strip()
tot=fa=0
for q in qs:
    k=str(key[q['fid']]['answer'])
    for f in cats[q['cat']]:
        if f==q['fid']: continue
        w=str(key[f]['answer'])
        if norm(w)==norm(k): continue
        tot+=1; fa+= (A.grade(w,k)==1 or A.eq_ok(w,k))
print(tot,fa)                                        # 1354 0
EOF

# C7 泄漏扫描覆盖率（28 个值其实只覆盖 79 题）
python3 - <<'EOF'
import json,sys; sys.path.insert(0,'code/guard'); import leakscan as L
key=json.load(open('data/answers.json')); qs=json.load(open('data/questions.json'))
def d(v):
    v=str(v); return len(v)>=8 and (any(c.isdigit() for c in v) or '-' in v or '/' in v or any(c.isupper() for c in v))
vals={str(key[q['fid']]['answer']) for q in qs}
sel={v for v in vals if d(v)}-L.GENERIC
print(len(sel), sum(1 for q in qs if str(key[q['fid']]['answer']) in sel))   # 28 79
EOF

# C8 脱敏计数
python3 - <<'EOF'
import glob,collections
c=collections.Counter()
for p in glob.glob('data/**/*.jsonl',recursive=True):
    s=open(p).read()
    c['key=']+=s.count('NEW_API_API_KEY='); c['sk-REDACTED']+=s.count('sk-REDACTED'); c['=REDACTED']+=s.count('NEW_API_API_KEY=REDACTED')
print(c)   # key= 297 / sk-REDACTED 57 / =REDACTED 241
EOF

# C9 完整性 + 44,525 核对
shasum -a 256 -c data/MANIFEST.sha256                  # 51/51 OK
shasum -a 256 -c corpus/MANIFEST.sha256                # 401/401 OK
python3 -c "import json; r=json.load(open('repos.json')); print(sum(v['files'] for v in r.values()))"   # 16648
```
