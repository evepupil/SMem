# SMem 评测包独立全维度评审

## 一句话总判定

**需修正。** 题目级主结果可以由当前包独立重算，方向也在交错轮中复现，但发布包仍包含无法由包内数据支持的叙述、过时的 `report.html`、不完整的执行与审计证据，以及会让重跑对照臂直接取得答案键的公开网络通道。

本评审按当前目录快照完成。`python3 code/analyze.py` 返回 0，且输出的主臂计数、区间和配对结果与当前 `stats.json` 一致，六个主臂各 150 行且 id 唯一，`python3 code/grade_v5.py --selftest` 返回 0，Python 编译检查返回 0，`data/MANIFEST.sha256` 与 `corpus/MANIFEST.sha256` 当前均通过。脚本还会额外生成 `audit.empty_answer_rows_interleaved` 字段，当前 `stats.json` 未包含该非主结果字段。包目录没有 `.git`，`git status` 无法提供提交 SHA 或 dirty 状态，因此发布 provenance 仍未冻结。

## 各维度评分

| 维度 | 评分 | 判断 |
|---|---:|---|
| 统计方法 | 68 | 主臂点估计、Wilson 区间、McNemar 方向和交错轮结果可复算，聚类单位和子集分母仍有缺陷 |
| 判分正确性 | 76 | 当前 `grade_v5.py` 已复用 `analyze.py`，拒答和否定规则有回归自测，规则仍偏宽且 CLI 复算入口不完整 |
| 安全与隔离 | 35 | 关键泄漏曾真实发生，当前数据使用 v1 防护，网络、共享目录、同 UID 和事后转录封存仍不能证明无泄漏 |
| 数据完整性 | 78 | 主数据各 150 行、id 和元数据一致，清单当前通过，统计元数据与仓库口径仍有冲突 |
| 文档真实性 | 45 | README 已披露大量限制，但仍有不可成立的数字，`report.html` 保留旧结论，章节间存在矛盾 |
| 可复现性 | 32 | 统计层和语料层可复算，执行层缺 28 个快照、`smem` 二进制、root 配置、sudoers 和真实审计工件 |
| 实验设计与外推 | 38 | 能测到“结构化记忆被取回并照用”，不能支持真实工程正确率、检索质量或过期记忆处理结论 |

## 问题清单

| 编号 | 严重度 | 描述 | 证据 | 建议修法 |
|---|---|---|---|---|
| F1 | 阻断 | README 把一个无法成立的“常识切分”写成定量结论。`答案键 = 常识时，对照组 35/38 全中，反之 0/55 全错`既缺少标注文件，也超过每个对照臂的总正确数。 | `README.md:299`。主轮对照总正确数只有 Claude 13/150、Codex 17/150、DSH 14/150，见 `stats.json:57-104`。`35/38` 需要单个对照臂至少 35 个正确，三个臂都不可能达到。 | 删除该句，或随包加入逐题 `is_prior` 标注，并明确是单臂、三臂合计还是题级比例。重新计算后再写入 README。 |
| F2 | 阻断 | `README.md` 对答案值聚类给出相反说法。设计表说它只见于历史评审且未进入 `analyze.py`，限制项又说“按事实聚类、按答案值聚类的区间都给了，见附录”，包内没有该附录。 | `README.md:23` 与 `README.md:256`。`code/analyze.py:360-380` 的 `cluster_ci` 只按 `fid` 重采样。当前样本有 56 个答案值，其中 41 个值在题目行中重复，135/150 行使用共享值。 | 统一文档口径。建议在 `analyze.py` 和 `stats.json` 增加按答案值聚类区间，并明确对照臂的相关性会使 CI 明显变宽。 |
| F3 | 阻断 | `report.html` 不是当前统计结果的可信发布物，至少三处仍引用旧数字或旧定性结论。 | `report.html:370` 写共享答案值 34，实际是 36 个跨仓库共享值。`report.html:356` 的 genfiles 剔除区间上界写 5.9%，当前值为 Claude 4.4%、Codex 6.6%、DSH 3.7%，见 `stats.json:1114-1120`。`report.html:344-346` 把记忆臂 430 条逐字副本写成 100%，当前主轮为 430/435，余 5 条靠 `eq_ok`。 | 由当前 `stats.json` 重新生成 `report.html`，然后对 README、HTML、stats 做一致性检查。发布前禁止手工维护重复数字。 |
| F4 | 重要 | 子集表和 `no_genfiles` 敏感性分析把三道正式剔除的污染题继续计入 150 分母，导致表格不是 README 所称的正式 n=147。 | `code/analyze.py:195-210`、`code/analyze.py:400-408` 没有过滤 `CONTAMINATED`，而 `code/analyze.py:334-343` 的 clean 指标有过滤。剔除三题后，inferable 分母为 48，三 harness 记忆/无记忆分别为 39/48 与 8/48、48/48 与 10/48、45/48 与 11/48。has_source 分母为 50，结果为 44/50 与 5/50、49/50 与 7/50、47/50 与 5/50。 | 所有正式口径的子集函数统一排除 `CONTAMINATED`，或同时展示 150 与 147 两列并写明分母。`has_source` 另应拆出 5 道 `__global__` 题。 |
| F5 | 重要 | “有源码仓库上记忆臂更差”只是方向性观察，不能写成可外推结论。样本差异很小，且 `has_source` 实际混入全局题。 | `README.md:104-113`。空仓库是 98 题，有源码加全局是 52 题。主轮 Claude 错误为 5 对 6，DSH 为 0 对 3，Codex 为 0 对 1。`code/analyze.py:195-200` 以 `repo not in empty` 把 `__global__` 归入 has_source。 | 改为“方向上略低，当前样本不足以区分噪声”，删除“真实仓库占比更高时效果会更低”的外推。单独报告真实源码题与全局题。 |
| F6 | 重要 | 主结论的比例差 CI 是独立样本 Newcombe 混合 Wilson 区间，而代码注释称其为 paired proportions。题目本身配对，CI 的推断对象和 McNemar p 值并不一致。 | `code/analyze.py:410-425` 先分别计算两组 Wilson 区间，再合成差值。`code/analyze.py:382-398` 的 p 值才是按 id 配对的精确 McNemar。README 的区间数值可以复算，但不能称为配对 CI。 | 注释改为 independent-sample Newcombe，并在正文说明区间没有利用配对结构。若需要配对 CI，改用配对 bootstrap 或明确的 paired difference 区间。 |
| F7 | 重要 | 聚类稳健性只按事实 `fid` 聚类，低估了对照臂因共享答案值产生的相关性。 | `stats.json:1071-1095` 的 `cluster_ci` 只包含 6 个 fid bootstrap 区间。样本题目 150 行对应 128 个事实，56 个答案值中 41 个在题目行重复，最高频答案 `no` 有 10 行，`quarterly` 有 6 行。 | 增加答案值聚类或题目生成簇的稳健区间。对照组基线应把“同一先验答案造成的相关性”列为主要不确定性来源。 |
| F8 | 重要 | 类别级检查的多重比较和极小类别没有被充分处理。README 只把 16×3 写成 48 次，实际还报告了跨轮、子集和敏感性结果。 | `README.md:259`。类别样本含 `style`、`noverbose`、`uilang` 各 1 题，`uiverify` 2 题，见 `stats.json:106-420`。`code/analyze.py:441-458` 的 `noninferable_check` 只统计 `rc=0` 完成样本，和正文 ITT 口径不同。 | 把类别结果标为探索性，给检验族和校正方法，n≤2 只作描述。`noninferable_check` 改为 ITT，或在文档明确完成样本分母。 |
| F9 | 重要 | 对照臂超时和供应商错误显著影响效应量。ITT 是合理主口径，但 README 没有把完成样本结果作为同等显著的敏感性结果展示。 | `stats.json:57-104`。Claude 无记忆为 13/150，完成样本 13/127=10.2%。DSH 无记忆为 14/150，完成样本 14/78=17.9%，另有 65 个 `rc=-1` 和 7 个 `rc=1`。交错轮仍有 Claude 54、Codex 29、DSH 56 个 `rc=-1`，见 `stats.json:771-847`。 | 主文同时报告 ITT 和完成样本，解释超时是否与题目难度相关。不要用“超时不是成绩差异来源”概括为因果结论。 |
| F10 | 重要 | 当前数据的隔离证据不足以支持“无泄漏”强断言。第一轮使用 v1，v2 脚本明确标为下一轮，且关键防护依赖评测机上的 root 安装和未随包交付的配置。 | `code/guard/README.md:7-24` 明确当前 900 条由 v1 产生，v2 没有用于当前数据。`code/guard/iso-run.txt:1-10` 只隔离 `/tmp` 和 `/var/tmp`。`README.md:261-267` 自己承认 `/dev/shm`、`/run`、同 UID、共享仓库和扫描覆盖限制。 | 将安全结论降级为“在已披露边界内未发现答案传递”。提供实际运行所用 sudoers、wrapper、root 权限、审计目录权限、代理配置和安装版本。用 v2 重新跑一轮后再声明零泄漏。 |
| F11 | 阻断 | 公开包包含 `answers.json`，而执行器没有网络隔离。只要评测机能访问公开仓库，对照臂可以下载答案键，且现有扫描器、tmpfs 和本地审计都不会发现网络取数。 | `code/guard/README.md:47-50` 明确 `iso-run` 不隔离网络，并承认公开 `answers.json` 时可回传答案。`code/run_v5.py:26-30` 只用 `sudo`、mount 包装和环境清理，没有网络命名空间或 egress 策略。 | 运行期答案键必须留在服务端或使用每次运行随机盐值。对 agent 使用无外网 net namespace 或出口白名单，并在审计中记录连接目标。 |
| F12 | 重要 | 共享工作树和共享 UID 仍是跨臂通道。当前 `repo_guard.sh` 只是事后 manifest 比较，不能阻止 agent 在运行中写入，也不能覆盖其他共享路径。 | `code/guard/repo_guard.sh:5-9` 承认两臂共用可写树，`repo_guard.sh:24-39` 只在 seal/verify 时计算哈希。`README.md:264-265` 承认共享仓库和同一 UID。历史真实事件见 `README.md:219-237`，`/home/agent/tmp_probe/store_hits/` 曾有 1261 个文件含笔记原文。 | 每臂使用独立 UID 和独立只读仓库副本或 overlayfs。把目录写入阻断放到运行时，不能只依赖事后校验。 |
| F13 | 重要 | 审计封存不是 fail-closed。`seal_audit` 找不到转录时直接返回 0，复制失败也被吞掉，且源文件位于 agent 可写 HOME。 | `code/run_v5.py:147-180` 中 `if not srcs: return 0`，复制异常 `except Exception: pass`。调用处 `code/run_v5.py:299` 不检查封存数量。README:346 承认第一轮 DSH 无审计痕迹。 | root 侧创建不可写审计目录，使用 out-of-band open/exec/connect 采集，按臂和题目断言预期记录数，缺失即标记未审计并从安全结论中排除。 |
| F14 | 重要 | v1 泄漏扫描覆盖不足，当前数据不能由 v2 扫描器追溯证明。v1 只对“distinctive”答案值扫描，短答案和具体命令被跳过。 | `code/run_v5.py:74-112` 只选长度、数字、连字符、斜杠或大写满足条件的答案。`README.md:266` 自报 56 个答案值只覆盖 28 个，覆盖 103/150 题。v2 `code/guard/leakscan.py` 标为下一轮，且它仍对 generic 值跳过。 | 采用每题随机 nonce 和 note/index 绑定，扫描 agent 能读的全部路径。记录扫描失败、不可读文件、超时和跳过清单，不能把“没搜到”当作“没有泄漏”。 |
| F15 | 重要 | 两套判分入口当前逻辑等价，但 `grade_v5.py` 已不再提供 README 所暗示的独立 JSONL 批量判分 CLI。 | `code/grade_v5.py:1-42` 只 re-export `analyze.py` 并支持 `--selftest`，没有读取答案文件、输入 JSONL 或输出 graded 文件的代码。`python3 code/grade_v5.py --selftest` 通过，说明自测通过，不等于公开批量判分入口可用。 | 添加明确的批量判分命令和使用示例，或在 README 中把它描述为库和自测模块。为 `grade`、`eq_ok`、否定、拒答、前缀和边界匹配加入随包回归样例。 |
| F16 | 重要 | 判分规则允许较宽的 token 子集和边界 substring，虽然当前样本未发现额外主臂分歧，仍可能把带否定或推断性解释判为正确。 | `code/analyze.py:59-86` 允许 `set(et) <= set(at)` 且答案最多多 6 个 token，再执行边界 substring。当前 `negates()` 已补上否定保护，`grade_v5.py --selftest` 通过，但没有随包的全量合成测试集。 | 把判分器改为公开的结构化答案解析，或将所有宽松规则对应的合成正反例纳入包内测试，报告规则覆盖边界。 |
| F17 | 重要 | 失败模式统计把 `Check the notes.` 这类普通错答归为“先验压过记忆”，定性结论过度。 | `README.md:142-151` 写三个记忆臂合计 15 条全部是先验覆盖。`stats.json:114-116` 的 `failure_modes` 为 Claude 11、Codex 1、DSH 3。Codex 的错误样本是 `global::uiverify#1`，输出 `Check the notes.`，不是一个可判定的先验答案。 | 增加 `non_answer` 或 `other_wrong` 类别，并把真正可观测的先验冲突样本单独列出。 |
| F18 | 重要 | 语料是按答案键反写的一题一条笔记，检索几乎是 O(1)，因此主结果测的是“工具取回并服从固定答案”，不是 SMem 的真实检索质量。 | `corpus/README.md:39-49` 明确语料根据答案键编写、无同义表述、无干扰项、笔记永远正确。`README.md:291-307` 也承认没有多跳、过期和代码冲突场景。 | 发布标题和结论只保留“结构化单点取回实验”。增加自然语言改写、干扰笔记、过期条目、代码冲突、多跳和任务级行为题后再评价真实记忆系统。 |
| F19 | 重要 | 实验奖励盲从错误记忆。作者明确把 `moment` 的 `go test` 等反常识笔记当作 ground truth，模型相信现实代码就被判错。 | `README.md:291-307` 明确写“本评测把按错误笔记作答判为正确”，并承认模型先验在若干题上可能是现实正确答案。 | 将“记忆正确性”和“事实真实性”分成两个标签，增加代码或外部事实作为第三方校验，分别报告取回率、服从率和真实正确率。 |
| F20 | 重要 | 执行层无法按 README 从零复现。语料已提供，但仓库快照、`smem` 二进制、模型网关、三个 harness、root wrapper、sudoers、代理和审计服务都不在包中。 | `README.md:389-409` 只提供环境变量和“部分可复现”声明，`README.md:405` 之后仅描述评测机环境。`code/run_v5.py:5-12` 默认路径仍是 `/home/agent`、`/root/bench`、`/home/memstore`。`python3 code/run_v5.py --h claude --cond smem --ids-file ...` 在当前包外部依赖缺失时无法启动。 | 提供容器或明确的安装脚本、仓库快照归档、二进制版本和 SHA、代理配置、root 组件、sudoers 示例、完整执行命令和预期输出。把“统计可复算”和“实验可重跑”分开写。 |
| F21 | 重要 | 发布 provenance 未冻结。当前目录没有 Git 元数据，无法给读者一个提交 SHA，也无法证明 README、stats、HTML、manifest 是同一 postimage。 | `git status --short --branch` 在包目录返回 `not a git repository`。数据 manifest 当前通过，但需要手工重生成，历史评审记录显示 manifest 曾因改动而失效。 | 发布 tarball 或 Git tag，提供总包 SHA256、文件清单生成命令和 CI 校验。任何文件变化都必须重新生成 manifest 和 HTML。 |
| F22 | 次要 | `stats.json.meta.repos` 把 `__global__` 计为第 29 个 repo，而 README、`repos.json` 和 `audit.repos` 都按 28 个真实仓库。 | `stats.json:1-7` 为 `meta.repos=29`，`stats.json:1162-1167` 为 `audit.repos=28`。`code/analyze.py:156-157` 没排除 `__global__`，`code/analyze.py:466-468` 排除了。 | 统一 `meta.repos` 和 `audit.repos` 的定义，建议改成 28，并另列 `global_questions=5`。 |
| F23 | 次要 | README 的跨轮显著性措辞精度不对。最小 McNemar p 是 0.2891，不是“大于 0.29”。同时“对照组始终 ≤11%”和 11.3% 冲突。 | `README.md:58` 写 `p 全大于 0.29`。当前交错与主轮逐题配对重算的最小 p 为 DSH 记忆臂 0.2891。`README.md:62` 写 `≤11%`，而 `stats.json:73-88` 的 Codex none 为 11.3%。 | 改为 `p ≥ 0.289`，并把上限写为 `≤11.3%` 或直接列出三组数。 |
| F24 | 次要 | 语料文件数量在不同文档中不一致，且计数混入 `.git`、锁文件和 manifest。 | `README.md:358` 写 426 个文件，`corpus/README.md:3` 写 428 个文件。当前实际 `find corpus -type f` 为 428，其中 26 个在 `corpus/global/.git`，29 个 `.smem.lock`，1 个 manifest，370 个 Markdown。 | 明确定义“语料文件”只计 Markdown，或分别列总文件、Markdown、项目目录和辅助文件，避免把内部 Git 仓库作为实验自变量。 |
| F25 | 次要 | `answers.json` 的 340 个条目都有 `aliases` 字段但全部为空，判分器不读取它，实际等价规则藏在代码中。 | `data/answers.json` 的 schema 只有 `answer` 和空 `aliases`。`code/analyze.py:97-124` 使用手写 `EQUIV`，没有读取 aliases。 | 删除未使用字段，或填充并让判分器读取，再提供规则覆盖和冲突处理测试。 |

## 统计方法核验结果

当前主轮 150 题的重算结果如下。六个 JSONL 均为 150 行且 150 个唯一 id。

| Harness | 无记忆 | 有记忆 | 比例差 | 95% CI |
|---|---:|---:|---:|---:|
| Claude Code | 13/150 = 8.7% | 139/150 = 92.7% | 84.0 pp | 76.3–88.8 |
| Codex CLI | 17/150 = 11.3% | 149/150 = 99.3% | 88.0 pp | 81.2–92.2 |
| DSH | 14/150 = 9.3% | 147/150 = 98.0% | 88.7 pp | 81.8–92.6 |

剔除 `colinhacks_zod::branch#3`、`global::style#3`、`global::noverbose#2` 后，正式口径为 n=147，结果为 Claude 136/147 对 11/147，Codex 146/147 对 14/147，DSH 144/147 对 12/147。对应提升是 85.0、89.8、89.8 pp。三组精确 McNemar p 分别为约 2.35e-38、1.24e-38、1.84e-40，主结论的方向和显著性成立。

交错轮不是“所有数字相同”，但方向复现。clean 结果为 Claude 91.2% 对 8.2%，Codex 98.0% 对 10.2%，DSH 95.2% 对 9.5%。交错轮配对中记忆独对为 122、130、128，无记忆独对均为 0。跨轮逐题 McNemar 的最小 p 为 0.2891，因此“没有检测到轮次差异”成立，精确措辞应为未校正 p ≥ 0.289。

按答案值而非 `fid` 聚类时，样本依赖更强。150 行中 56 个答案值有 41 个在题目中重复，135 行属于共享值。对照臂正确率因此不应只用题目级 Wilson 区间表达精度。

## 判分正确性

当前 `grade_v5.py` 已通过 `analyze.py` 的单一实现导出 `clean`、`toks`、`grade`、`eq_ok`、`EQUIV` 和 `REFUSAL`，自测包含拒答、否定和等价改写，`python3 code/grade_v5.py --selftest` 输出 `selftest: 0 failure(s)`。这解决了历史版本中两套判分器漂移的问题。

人工抽样核对了答案键、题干、主轮回答和语料的对应关系。记忆臂正确行主要是笔记中的答案副本，`uiverify` 的 `Verify the source.`、`Verify the current source.` 等 5 条依赖 `eq_ok`。对照臂的长篇拒答不会因为开头出现 `No` 而全部成立，当前 `REFUSAL` 规则能拒绝 `no idea` 和类似表达。

判分仍有两个边界。第一，非 yes/no 答案采用 token 子集和边界 substring，解释性长句可能被视为正确。第二，`grade_v5.py` 当前只提供模块和 selftest，没有独立的 JSONL 批量命令，因此第三方只能调用 `analyze.py` 或自行导入函数，CLI 复核路径不完整。

## 安全、隔离与泄漏

当前包提供了不少真实负面证据，这些部分可信。README 记录过 `/home/agent/probe_x/`、SQLite 对话历史、`.smem` 副本、仓库内笔记和 `/tmp` 结果文件等通道，且记录过一次 1261 文件的跨臂残留。它还披露第一轮 DSH 没有可审计转录，说明作者确实发现过链路问题。

这些证据同时说明安全结论不能升级为“无泄漏”。当前数据由 v1 的 `iso-run.txt` 产生，v2 隔离脚本明确写成下一轮工具。v1 只隔离 `/tmp` 和 `/var/tmp`，扫描器按答案值特征筛选，当前运行期也没有网络隔离。发布后的 `answers.json` 可被可出网的 agent 下载，形成扫描器完全看不到的取答案路径。

`seal_audit()` 读取 agent 自己可写的转录目录，找不到源文件时返回 0，复制异常被吞掉，调用者也不检查预期封存数量。这个机制可以证明“留下的文件没有命中某些规则”，不能证明 agent 没有读取或读取后删除答案。

## 数据完整性与清单

数据结构本身较完整。`questions.json` 有 150 个唯一题目、128 个唯一 `fid`、29 个题目 repo 名，其中 28 个是真实仓库、5 题属于 `__global__`。`repos.json` 有 28 个仓库，其中 19 个空快照。答案键有 340 个事实条目，样本所需 fid 全部存在。

当前 `data/MANIFEST.sha256` 有 46 项并通过，`corpus/MANIFEST.sha256` 有 427 项且当前通过。清单通过只证明当前文件字节匹配清单，不能证明实验执行环境和审计目录随包存在。当前目录不是 Git 工作树，无法为本快照提供提交身份。

## 文档真实性

README 对人工构造语料、反常识答案、空仓库占比、未完成样本、提示词约束、题干污染和实验不能外推到真实工程等限制披露充分，属于可信部分。`stats.json` 的主轮、clean、interleaved、paired、effect_ci 和失败计数可以由 `analyze.py` 重现。

文档仍不能直接作为发布说明。`README.md:299` 的 35/38 和 0/55 是硬错误，`report.html` 仍含 34、3.7–5.9% 和 430/100% 等旧口径，README 的答案值聚类说明互相矛盾。README 把完成样本和 ITT、fid 聚类和答案值聚类、真实仓库和全局题混在同一叙事中，读者很容易把 +85–90 pp 当作真实工程正确率增益。

## 可复现性

统计层复现通过。命令 `python3 code/analyze.py` 在当前包内读取 `data/*.jsonl`、`questions.json`、`answers.json` 和 `repos.json`，输出与当前 `stats.json` 一致。语料层也可检查笔记中是否出现答案。

执行层只能算部分复现。README 自己承认没有 28 个仓库快照和 `smem` 二进制，包内也没有 Claude、Codex、DSH 的安装锁定、代理服务、模型端点配置、root wrapper 安装、sudoers、agent/memstore 用户创建、审计目录权限和实际转录。`run_v5.py` 的环境变量只是路径覆盖，并不补齐这些依赖。README 中的执行示例也不能在干净机器上直接运行。

## 实验设计与外推边界

实验设计可以回答一个窄问题。给定固定问题、固定答案键、固定 Markdown 笔记和可访问的 `smem` 入口，harness 是否能检索并按笔记输出。这个问题上三种 harness、两轮调度和配对结果方向一致。

它不能回答以下更大的问题。语料不是自然产生的团队记忆，笔记文件名直接对应题目主题，答案永远正确且没有干扰。大部分仓库为空，题目是单跳短答案，提示词要求只输出答案，答案空间只有 56 个值且 41 个值重复。评测还把现实上可能正确的代码先验判为错误，把盲从错误笔记奖励为正确。没有过期记忆、冲突消解、任务级行为、多跳推理或 `AGENTS.md`/`CLAUDE.md` 对照，因此不能外推到真实项目正确率、记忆检索质量或团队流程执行质量。

## 你认为可信的部分

1. 当前 6 个主臂的 150 行计数、`rc` 分布、Wilson 区间和主轮比例可以从包内数据重算。
2. 147 题正式口径的三组提升和精确 McNemar 方向成立，Codex 的一个“无记忆独对”反例也保留了，没有被写成零反例。
3. 交错轮复现了大幅记忆优势，且三组交错配对均没有无记忆独对。
4. 语料公开后，第三方可以逐题核对答案是否写入对应笔记。语料的人工构造性质也在 `corpus/README.md` 中明示。
5. 失败和污染历史没有被完全隐藏。`data/void/README.md` 说明了代理退化导致的作废记录，README 说明了 DSH 审计缺失和跨臂残留事件。
6. 当前判分模块自测通过，历史上发现的拒答、否定和等价改写问题已进入代码路径。

## 我重算后发现与文档不符的数字

1. `README.md:299` 的 `35/38` 与 `0/55` 无法由三组对照臂总正确数 13、17、14 支持，且 38+55 不等于 150 或 147。
2. `stats.json:4` 的 `meta.repos=29` 包含 `__global__`，真实仓库数和 `audit.repos` 是 28。
3. 题目行中 56 个答案值有 41 个重复，135/150 行使用重复值。README 当前的 36 是跨仓库共享值口径，不能替代题目行聚类口径。
4. `README.md:58` 的“McNemar p 全大于 0.29”应为最小 p=0.2891，精确说法是 p ≥ 0.289。
5. `README.md:62` 的“对照组始终 ≤11%”与 Codex none 的 11.3% 不符，应直接列数或写 ≤11.3%。
6. 正式剔除污染题后，inferable 分母为 48，不是统计脚本当前子集输出使用的 51。clean 结果依次为 Claude 39/48 与 8/48，Codex 48/48 与 10/48，DSH 45/48 与 11/48。
7. 正式剔除污染题后，has_source 分母为 50，不是当前 52。clean 结果依次为 Claude 44/50 与 5/50，Codex 49/50 与 7/50，DSH 47/50 与 5/50。
8. 正式剔除污染题后，genfiles 以外分母为 133。结果依次为 Claude 122/133 与 4/133，Codex 132/133 与 6/133，DSH 130/133 与 3/133。
9. 干净 147 题中有 8 道题六个主臂全部答对，分别来自 6 道 genfiles、1 道 doclang 和 1 道 branch。三组对照臂的 11、14、12 个正确中各有 8 个落在这 8 道题上。
10. 若剔除 `genfiles`、`branch`、`doclang`、`uiverify`、`noverbose`、`style` 六类，clean 分母为 112，三组记忆/无记忆为 Claude 104/112 与 1/112，Codex 112/112 与 2/112，DSH 109/112 与 1/112。这个敏感性结果更能说明对照组正确主要来自少数可猜类别，但当前 README 没有给出。
11. `report.html` 的共享答案值 34 应为 36，genfiles 剔除对照上界 5.9% 应为 6.6%，430 条逐字副本应写为 430/435，而不是 100%。
12. 语料目录当前共有 428 个文件，其中 370 个 Markdown、29 个 `.smem.lock`、26 个嵌入式 Git 文件和 1 个 manifest。README 写 426，`corpus/README.md` 写 428，二者口径不一致。

