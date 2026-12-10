# SMem 判分与数据一致性审查

## 评审基线

本报告针对协调者冻结的 postimage。冻结版本的 SHA-256 已核验，data/MANIFEST.sha256 列出的 33 项全部返回 OK。审查脚本在临时副本运行，未覆盖原 stats.json。

## 发现

### 1. [阻断] err 字段泄露疑似 API 凭证

run_v5.py 将 DSH 的环境变量作为 env KEY=value 命令参数传给子进程，异常路径又把 str(e)[:800] 写入 err。TimeoutExpired 文本因此包含命令行参数。

实际扫描输出：

~~~text
data/dsh_none.jsonl occurrences=65 unique_values=1 value_lengths=[51]
text_files_with_env_key_value_pattern=5
formal, run1, legacy_replicates and void JSONL occurrences=241
~~~

值未在报告中复述。65 条是 rc=-1，7 条 rc=1 的供应商错误没有该字段。替身执行器输出：

~~~text
TimeoutExpired -> ('', -1, "Command '['env', 'NEW_API_API_KEY=FAKE_REDACTED_SENTINEL']' timed out after 5 seconds", 0.0)
~~~

应立即确认并轮换该凭证，清理正式及归档记录。执行器应避免把密钥放入 argv，err 只写脱敏后的异常类型和诊断。

### 2. [高] 生产判分和复算判分不一致

grade 函数在两份代码中逐行等价，但 analyze.py 的统计使用 grade 或 eq_ok，grade_v5.py CLI 只使用 grade。analyze.py 还有中文等价表，生产 eq_ok 没有。

实测 21 个 JSONL 文件共 2,835 行：

~~~text
grade_parity_rows=2835 compared=2835 disagreements=0
eq_parity_rows=2835 analyze_eq_hits=20 production_eq_hits=19 disagreements=1
global::uilang#2 answer='中文' expected='chinese' analyze=True production=False
~~~

正式六臂用 production grade 与复算总分比较：

~~~text
claude_smem 137 -> 139
codex_smem 148 -> 149
dsh_smem 145 -> 147
claude_none 13 -> 13
codex_none 16 -> 17
dsh_none 14 -> 14
~~~

应抽出一份共享的完整评分函数，让两个入口和 rc 口径一致。

### 3. [高] eq_ok 会接受否定和失败陈述

新规则只检查答案同时出现 verif 和 source 或 code，不检查肯定语气、否定词、失败状态或先后条件。

对 verify source first 的实际输出：

~~~text
'Verify the source.' -> eq_ok=True
'Do not verify the source code.' -> eq_ok=True
'Verification failed because the source is missing.' -> eq_ok=True
'The source code says verification is unnecessary.' -> eq_ok=True
~~~

中文规则同样会把 请不要用中文 判成 chinese。现有同类别注入为 1,354 个题目配对、998 个不同事实配对，误判 0 个，但没有覆盖上述否定句式。

应只接受明确定义的肯定改写，并加入否定、失败和不确定反例。

### 4. [中] yes/no 规则既误杀前缀又误收拒答

规则只比较清理后的首个词。150 道题套四种模板的输出：

~~~text
答案是 {}        pass=135/150 false_negative=15
The answer is {}. pass=135/150 false_negative=15
{}               pass=150/150 false_negative=0
{} is correct.   pass=150/150 false_negative=0
总计             pass=570/600 false_negative=30 rate=5.0%
~~~

正式数据有一条答案键为 no 的长拒答以 no convention 开头，仍被判正确。合成 grade('yes, actually no', 'yes') 也返回 1。反向 no/yes 均返回 0。

应解析完整答案句，允许规定的前缀，拒绝不确定和自相矛盾文本。

### 5. [中] token 子集规则会接受错序和错误命令

实际边界探针：

~~~text
expected='task check', answer='deno task check' -> grade=1
expected='task check', answer='check task' -> grade=1
expected='weekly', answer='biweekly' -> grade=0
expected='weekly', answer='bi-weekly' -> grade=1
expected='foobar', answer='foo_bar' -> grade=1
expected='/opt/bin/check', answer='/tmp/opt/bin/check' -> grade=0
5017-character answer with 6 tokens against weekly -> grade=1
~~~

答案键有 task check 与 deno task check 两种值，但当前抽样没有把这对放在同一类别注入中，所以 0/1354 不能覆盖该反例。应对命令、路径和标识使用顺序敏感匹配，并增加字符上限。

### 6. [中] stats.audit 是硬编码，和实测审计不符

analyze.py 直接写入 parity_n=1382、specificity_n=103、false_negative_rate=0.0。当前逐条实际遍历 2,835 行，四种噪声模板实测 30/600 误杀。

~~~text
audit parity_n=1382 specificity_n=103 false_negative_rate=0.0
~~~

应由可执行审计脚本生成这些字段，写明样本范围和去重口径。

### 7. [中] failure_modes 把 Check the notes. 归为 hedged

分类规则只要错误答案含 memory、note、stale 或 caveat 就归为 hedged。正式错题分类合计是 15，但 Codex 唯一 hedged 项是普通的 Check the notes.。

~~~text
claude wrong=11 hedged=0 prior_override=11
codex wrong=1 hedged=1 prior_override=0
global::uiverify#1 answer='Check the notes.' expected='verify source first'
dsh wrong=3 hedged=0 prior_override=3
failure_mode_sum=15
~~~

总数自洽，分类含义不自洽。应改成表达不确定性的短语规则或人工标签。

### 8. [中] rc=0 空答案被算作有效样本

六臂均为 150 条，无重复 ID，ID 集合与题目一致，元数据匹配。dsh_none 有三条 rc=0 空答案：

~~~text
lodash_lodash::cadence#3
pydantic_pydantic::grade_cmd#3
expressjs_express::mirror#1
~~~

实测 rc0_rows=78、非空 rc0_rows=75、correct=14、acc_valid=17.9%；排除空答案后为 14/75=18.7%。ITT 14/150=9.3% 不变，但有效样本分母不严谨。valid 应定义为 rc=0 且答案非空。

正式 `dsh_none` 的退出码分布实测为 `{-1: 65, 0: 78, 1: 7}`。7 条 `rc=1` 的错误文本是供应商不可用或订阅不可用，且答案为空 6 条、非空 1 条；它们没有被错误计入正确数。

### 9. [中] runner 把任意异常都记成 rc=-1

run_v5.py 对所有 Exception 返回 rc=-1，analyze.py 把所有 rc=-1 叫 timeout。dsh_none 的 65 条 rc=-1 中只有 28 条 err 含 timed out 文本。

~~~text
TimeoutExpired -> answer='', rc=-1
FileNotFoundError('synthetic executable missing') -> answer='', rc=-1
~~~

应只把 TimeoutExpired 记作 timeout，其他异常分开记录。

### 10. [低] stdout 最后一行截取可能覆盖答案

run_v5.py 去掉空行后无条件取最后一行。替身输出：

~~~text
stdout='weekly\nAnswer: biweekly\n' -> extracted='Answer: biweekly'
stdout='no\nActually, yes\n' -> extracted='Actually, yes'
~~~

这会在 harness 把诊断或 token 统计写到 stdout 时覆盖答案。应优先使用结构化结果并让解析失败显式可见。本次没有完整 harness stdout，不能证明已影响正式记录。

### 11. [低] cluster bootstrap 对 JSONL 行顺序敏感

固定 random.seed(7) 仍不足以保证数据顺序无关。只打乱 claude_smem 的行顺序：

~~~text
原序 CI=[87.8, 96.7]
shuffle seed=1 CI=[88.1, 96.7]
shuffle seed=2 CI=[87.7, 96.7]
~~~

应按 fid 排序后采样，或保存重采样索引。

### 12. [中] 差值 CI 没有使用配对结构

Newcombe 区间只用两臂边际 k/n，不读取逐题配对。Claude 边际是 139/150 与 13/150，当前 discordants=126/0。保持边际、改变配对为 137/11，区间仍不变：

~~~text
effect_ci unchanged=[76.3, 88.8]
~~~

应明确这是边际比例差区间，或改用配对差值区间。

## 无问题项与复算结果

- clean 和 toks 在 2,835 条记录及答案键上无差异。另以 41,370 个合成标点、空白和 Markdown 输入比较，差异为 0。
- biweekly 对 weekly 的连写子串已拒绝，大小写、反引号和反向 yes/no 通过预期；连字符、下划线、错序和长答案问题见发现 5。
- 同类别错误答案注入为 1,354 个题目配对、998 个不同事实配对，误判通过 0 个，但没有覆盖 task check 与 deno task check。
- python3 code/analyze.py 在临时副本退出码 0、stderr 为空；复算 stats.json 深比较和字节比较均相等。正式主表为 Claude 139/150、Codex 149/150、DSH 147/150；无记忆臂为 13/150、17/150、14/150。CI、子集、paired、sensitivity、cluster CI、effect CI 和 noninferable_check 一致。
- 150 个唯一题目 ID、128 个唯一 fid，答案键 340 项，主臂 fid 均存在，manifest 数据哈希全部通过。
- McNemar 按 id 重算一致：Claude 126/0、Codex 133/1、DSH 133/0。敏感性题正确排除，未发现 off-by-one 或除零。

## 判分与数据层是否可以放心对外？

目前不能原样对外。最小修复集合：

1. 吊销并轮换 err 中的疑似凭证，清理正式和归档数据，重建 manifest。
2. 统一生产与复算完整评分入口，复核六臂分数。
3. 收紧 eq_ok 和 yes/no 规则，覆盖否定、失败、不确定、前缀和矛盾文本。
4. 收紧命令和路径 token 匹配，修复错序、前置子命令、连字符和超长答案误收。
5. 移除或自动生成 stats.audit 常量，修正 30/600 模板误杀与 false_negative_rate=0.0 的冲突。
6. 从有效样本分母排除 rc=0 空答案，修正 hedged 分类。
7. 分开 timeout 与其他异常，并明确差值区间是否为配对区间。

主表可从当前数据复算，六臂行完整，交叉题答案注入没有观察到误判通过。但凭证暴露和可构造的判分误收仍是公开发布阻断项。

