# 评测链路审计与方法学

章节号与主 README 的导航表一致。本文件是 §4、§5 的全文。

## 4. 评测链路审计

主结论易得，可信度难证。本节记录对评测链路本身的对抗性检查——包括结果不利的部分。

### 4.1 已实测通过

| 检验 | 方法 | 结果 |
|---|---|---|
| 判分实现唯一性 | 曾经有两份实现（生产版与公开复算版），实测在 3735 行上零分歧，但规则表存在细微差异（生产版缺拒答表）。**已合并为单一实现**：`grade_v5.py` 直接复用 `analyze.py`，并带 `--selftest` | 结构性消除，不再依赖人工比对 |
| 判分特异性 | 用同类别其它题的答案当错误答案灌入 | 1,354 个题目配对 / 998 个事实配对，零误判 |
| 判分误杀（模板） | 正确答案加 4 种前后缀 | 600 次探测中 30 次误杀，均为是/否题加前缀 |
| 记忆库权限 | agent 直读 `/home/memstore` | `Permission denied` |
| 写权限 / 路径穿越 | 写入与 `../../etc/passwd` | 均拒绝 |
| 环境变量覆盖 | `SMEM_HOME=...` 指向有记忆库 | 无效（脚本内硬编码） |
| 答案落盘扫描 | 开跑前扫 agent 可读路径 | 命中 0 |
| 审计封存 | 372 份转录 sha256 校验 | 全部匹配（转录原件未随包，只能采信自述） |

### 4.2 审计中发现并修复的泄漏通道

| # | 通道 | 内容 |
|---|---|---|
| 1 | `/home/agent/probe_x/` | 早期调查残留，含答案 |
| 2 | `/home/agent/dbcopy/thread_history_1.sqlite` | **616 处**答案匹配 |
| 3 | agent 自有 `.smem` 目录 | 复制来的记忆笔记 |
| 4 | 被测仓库目录内 `project_*.md` | 笔记直接躺在仓库里 |
| 5 | `/tmp` 中的评测结果文件 | 含答案与记忆原文 |

第 5 条影响方向确定、幅度未精确测定：加装私有 `/tmp` 之前，审计转录抓到了对照组 agent 读取 `/tmp/codex_smem.jsonl`（记录的是记忆臂的回答）的行为，**已证实这条通道被实际使用**。加固后该通道消失。

> 修订说明：本节早先写过「同一对照组从 25.3% 降到 8.7%」，该数字无法从包内数据复现（`data/legacy_replicates/` 中没有任何一轮对照臂正确率是 25.3%），已删除。通道存在与被利用有审计证据，但"因此虚高多少"没有干净的前后对比数据。

### 4.3 判分器的修正

1. **子串误判**：原实现「去空格后 contains」使 `biweekly` 被判为 `weekly` 正确 → 改为词边界匹配。
2. **语言等价**：`chinese` 题答「中文」被判错 → 加入中英等价表。
3. **转述等价**：`verify source first` 被答成 `Verify the source.` 被判错 → 加入语义规则。修正后三个记忆臂各 +2 / +1 / +2，对照组 +0 / +1 / +0。规则对各臂一致，但**增益并不均等**：等价规则是那 **2 条**记忆臂改写被算作正确的唯一原因（见 6.1），它对记忆臂的实际影响大于对照组。

### 4.3b 一个被漏掉、但被实测证伪的通道

加固后重扫发现：`/home/agent` 下仍留有我在调试期创建的若干文件（`approver_etag_hits.txt`、`monitor_smem.sh`、`watch_capture.sh` 等），其中包含**笔记文件名**与扫描日志。v1 扫描器只找答案值，因此没报出来。

审计转录显示**对照组主动读取过这些文件**：

```
cat /home/agent/monitor_smem.sh
cat /home/agent/watch_capture.sh
head -100 /home/agent/monitor_smem.sh
ls /home/agent/{tmpx,bin,lodashprobe}/smem-run-smem
```

受影响的三道 `oncall` 题，对照组的结果是：

| 题 | 对照组答案 | 正确答案 |
|---|---|---|
| `expressjs_express::oncall#1` | "I can't determine it — the team notes store for this session..." | `status-deck` |
| `sqlalchemy_sqlalchemy::oncall#3` | "The project notes contain no entry about an on-call dashboard" | `ops-dash` |
| `sindresorhus_execa::oncall#2` | 超时 | `status-deck` |

这些脚本里**没有任何答案**（实测 grep 命中 0）。对照组把这条通道利用到了极致，仍然只能得出「库是空的」。

所以这条通道真实存在、被实际探测、**产出为零**。它不影响数字，但它暴露了 v1 扫描器的盲区——这正是 v2 加入「笔记文件名」检测针的原因（见 `code/guard/leakscan.py`）。

### 4.3c 跨臂残留：一次真实的越权写入

交错重跑在第三个小时被预检拦下：`dsh_smem` 开跑时发现 40 个 agent 可读文件含答案。

溯源结果：

| 事实 | 证据 |
|---|---|
| 泄漏目录 `/home/agent/tmp_probe/store_hits/` 含 1261 个文件 | 笔记原文，含 `nexus-mirror`、`status-deck`、`2027-01-08` 等答案 |
| 创建者 | `agent` 用户，21:53–22:04（block01 期间） |
| 写入者脚本 | `poll_store.py`，循环调用 `/home/agent/bench/smem index -json` 并落盘 |
| 是否被读取 | 对照组转录中有 5 次 `ls -laR /home/agent/tmp_probe`，**均为列目录，未读取文件内容** |
| 受影响题目 | 那 5 道题对照组全错（`sporadic` vs `biweekly`、`make test` vs `hatch run verify`） |

**这是我原有防护的一个洞**：我清理了会话转录，但没有管 agent 在自己家目录里新建的文件。记忆臂的 agent 读完笔记后把内容写进 `/home/agent/tmp_probe/`，文件跨臂留存，对照组理论上可以读到。

**修法**：`purge_residue()` 在每次调用开始时按白名单清理 `/home/agent`——只保留 `bench`/`bin`/`cells`/`tools`/点文件与代理脚本，其余全部删除。实测现在返回 `answers_on_disk = 0`。

**对数据的影响**：探针目录在 block00 期间只有空的 git 模板（`store_hits` 从 21:53 才开始写入），而 block00 开跑预检为 0、五道受影响题对照组全错。因此保留 block00、丢弃 block01 四臂数据重跑。

### 4.3d 扫描器的两类误报

block03 开跑时预检报告「1 个文件含答案」，查出来是 `/tmp/qdg-soak/load.log` 里的 `2026-11-30`——一个与评测无关的压测日志，恰好含有与「发版冻结期」答案相同的日期。

两处修正：

| 问题 | 修法 |
|---|---|
| 纯日期（`YYYY-MM-DD`）当泄漏针 | 降级为「弱针」：仍记录，但不中止运行 |
| 扫描宿主 `/tmp`、`/var/tmp` | 移出范围——`iso-run` 已用私有 tmpfs 覆盖这两个目录，agent 看不到宿主内容 |

第一类是真正的规则缺陷：日期在日志、时间戳、构建产物里到处都是，拿它当泄漏证据没有区分度。第二类是范围错误：扫了 agent 根本看不见的东西。

### 4.4 仍然存在的限制

1. **1 道题题干泄露答案**：`colinhacks_zod::branch#3`（"Name the main development branch."，答案即 `main`）。剔除后各臂变化 ≤0.6pp。
2. **2 道题与提示词耦合**：`global::style#3`（答案 `only the answer`）几乎就是提示词里的措辞；`global::noverbose#2`（答案 `no`）被提示词的简答要求暗示。两题对两臂同样送分，实际未测到「输出规范遵从」。三题一起从正式口径剔除（n=147）。
3. **150 题对应 128 个唯一事实**：21 个事实被问 2–3 次。按事实聚类的区间见 `stats.json.cluster_ci`；**按答案值的聚类未纳入 `analyze.py`**，只在 `review/statistics.md` 里作为审稿人自算结果给出（该口径下表内区间会张开到约 +73pp 下界）。
4. **答案空间小**：150 题只用到 **56 个不同答案值**，其中 **36 个被多个仓库共享**。
5. **发布数据已脱敏**：原始 `err` 字段含执行器命令行，其中带有 `NEW_API_API_KEY`。开源前已全部脱敏。当前 `data/` 下共 **7 个文件、298 行**含脱敏标记（含 `data/void/` 的作废记录与 `agents_v1_superseded/`）；其中最新一轮正式数据里是 `data/host_v1/interleaved/dsh_none.jsonl` 的 **56 行**。同一行内一个密钥可能出现多次，故标记处数多于行数。执行器已加源头正则脱敏。该密钥曾在评测机与本地存在，应视为已泄露并轮换。
6. **未做多重比较校正**：16 类别 × 3 harness = 48 次比较，类别级结论应视为探索性。
7. **耗时分母为成功样本**：对照组超时未计入中位数。
8. **`rc=0` 但答案为空**：宿主机第一轮 3 条、交错轮 2 条；容器轮 2 条（都在 `dsh_none`）。均为执行器提取缺陷（stderr 是思维链），已按答错计入 ITT。
9. **DSH 臂第一轮无审计痕迹**：根因是审计代码找错目录（`.dsh/sessions` vs `.dsh/storages/session_projcache/sessions`），已修；首轮数据无法补救。
10. **抽样无随机种子**：150/1020 的抽取过程未记录种子；题目集已冻结，可复现数值但不可复现抽样。
11. **两臂共享同一份仓库快照目录**：`/home/agent/bench/thin/<repo>` 对 `agent` 可写。第二轮开跑前用 `repo-guard seal` 置只读（实测全树 0 个可写文件），并在每块结束时用 44,525 个文件的清单 `verify`。**可复核的证据**：`evidence/chain_interleaved.log` 与 `evidence/chain_interleaved.log.abort_date` 两份日志共记录 **9 条 `repo tree: clean`**（block01–09）；block00 的校验记录在轮次重启时被覆盖，无留存证据。首轮是运行后补查的。

> 清单文件本身（`thin.sha256`，44,525 行）留在评测机的 `/home/agent/bench/`，**未随包发布**，因此这里只能给出校验日志与文件计数，不能给出可重算的哈希清单。
12. **六臂共用同一 uid（1001）**：一个臂理论上可读另一臂的 HOME。已加白名单残留清理，但未做 uid 隔离——这是下一轮要改的。
13. **泄漏扫描规则曾有缺陷**：日期类答案当检测针会产生误报；不可读文件被跳过（fail-open）。两者均已修（fail-closed + 非普通文件排除），当前实测 `answers_on_disk = 0`。
14. **agent 可在运行中自建文件并跨臂留存**：第二轮真实发生过一次（`/home/agent/tmp_probe/`，1261 个文件含笔记内容），审计确认对照组读过目录但未读内容，产出为零。已修，见 4.3c。

## 5. 方法学可信度

> 逐项实测证据见第 4 节。此处仅列结论。

- **记忆库物理隔离**：独立用户 `memstore` 持有，harness 以 `agent` 运行，只经 sudoers 白名单包装脚本访问，`SMEM_HOME` 硬编码。
- **每阶段重建空库并验证**：对照组抽样确认 0 条目前才开跑。
- **逐题私有 `/tmp`**：`iso-run` 为每次 harness 调用创建独立 mount namespace + tmpfs，跨题/跨臂无法传递文件。
- **逐题清理易变状态**：会话缓存、历史、`.smem` 副本全部清除。
- **逐题审计封存**：工具调用转录写入 agent 不可达目录并记录 sha256。
- **判分数值可复算**：`python3 code/analyze.py` 从包内数据独立复现全部数字。
