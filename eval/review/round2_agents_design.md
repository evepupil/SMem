# 第二轮对抗式评审：第三个条件（纯 `AGENTS.md` / `CLAUDE.md` 臂）

**评审对象**：`README.md`（§2 第三个条件、§6.3、§7）、`code/gen_agents_md.py`、`code/agents_chain.sh`、`code/run_v5.py`、`corpus/`、`data/agents/*.jsonl`、`data/answers.json`、`stats.json`、`report.html`。

**评审方式**：不采信 README 的叙述，从 `data/agents/*.jsonl` + `data/answers.json` 重算全部数字；用 `git show HEAD~1` 还原「修全局题」之前的数据；用生成器对 `corpus/` 重跑一遍，核对「内容完全相同」；用本机安装的 dsh 0.2.2-rc.5 与 Claude Code 2.1.333 核对「harness 读取机制」。

---

## 0. 判定：**REQUEST CHANGES**

数字本身能复算（145/147 × 3，与 `stats.json`、`report.html` 一致），方向也大体成立：**在这个语料规模下，纯文本指令文件与 SMem 打平，Claude Code 上还更好**。但结论的**措辞**、**协议一致性**、**「已修缺陷」的可复核性**三处超出了证据，其中两处是审稿人从包内无法发现、只能靠重算才暴露的问题。

| # | 问题 | 位置 | 性质 |
|---|---|---|---|
| B1 | agents 臂的提示词**删掉了** `Do not search the filesystem or the web`，另两臂保留 | `run_v5.py:325-331` vs `:332-337` | **协议不一致**，未披露 |
| B2 | 「语料内容完全相同」不成立为无条件断言：4 条全局规则被注入到每个仓库文件 | `gen_agents_md.py:94-100`、`README.md:52` | 表述过强 |
| B3 | 「全局 5 题原由先验作答」与数据相反：修前 claude/dsh 5/5、codex 3/5，修后反而 −1/+1/−1 | `README.md:72`、`git HEAD~1` | **诊断错误** |
| B4 | 「已改为在 `globals/` 运行并逐题验证」在包内**不可复核**，且随包脚本互相矛盾 | `agents_chain.sh:35-42` vs `run_v5.py:432`、`run_v6.py` 缺失 | 不可复核 |
| B5 | 「打平 / 与用不用 SMem 无关」没有等效性检验，且两臂都贴着天花板 | `README.md:68,74` | **过度结论** |

**修法成本**：B2/B3/B5 是文字与一张表，不需要重跑；B1/B4 若不愿重跑 450 次，至少必须把协议差异与证据缺口写进正文和局限表——但那会把结论降级为「在本协议下未测到差异」。

---

## 1. 复算基线（先确认要审的数字是对的）

```bash
cd "$HOME/Documents/New project/smem-eval"
python3 - <<'PY'
import sys, json
sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json')); CONT={"colinhacks_zod::branch#3","global::style#3","global::noverbose#2"}
ok=lambda r:(r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer'])))
for h in ['claude','codex','dsh']:
    for c,p in [('none',f'data/{h}_none.jsonl'),('smem',f'data/{h}_smem.jsonl'),('agents',f'data/agents/{h}_agents.jsonl')]:
        rs=[json.loads(l) for l in open(p) if l.strip() and json.loads(l)['id'] not in CONT]
        k=sum(map(ok,rs)); print(f"{h:6s} {c:6s} {k}/{len(rs)} = {100*k/len(rs):.1f}%")
PY
```

输出与 `README.md:54-58` 完全一致：`claude 98.6 / codex 98.6 / dsh 98.6`，smem `92.5 / 99.3 / 98.0`，none `7.5 / 9.5 / 8.2`。**这一层没问题，下面的问题都不在算术上。**

一个容易被忽略的巧合：三个 harness 的 agents 臂都是 **145/147**，但**错的题不是同一批**——

```bash
python3 - <<'PY'
import sys,json; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json')); qs={q['id']:q for q in json.load(open('data/questions.json'))}
CONT={"colinhacks_zod::branch#3","global::style#3","global::noverbose#2"}
for h in ['claude','codex','dsh']:
    for r in map(json.loads,open(f'data/agents/{h}_agents.jsonl')):
        if r['id'] in CONT: continue
        ok=r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer']))
        if not ok: print(h, r['id'], 'rc=',r['rc'], 'ans=',repr(r['answer'][:50]))
PY
```
→ claude 错 `tj_commander.js::testfw#2`（答 `node --test`）、`global::uiverify#1`；codex 错 `redis_redis::tracker#3`（答 `Asana`）、`global::uiverify#1`；dsh 错 `redis_redis::tracker#3`（答 `Asana`）、`global::uiverify#2`（600 s 超时）。所以「三行都 98.6%」是不同题凑出来的，不是三次独立复现的同一结果，不能当作稳定性证据。

顺带一个值得写进正文的事实：codex 与 dsh 在 `redis_redis::tracker#3` 上**即使事实就在上下文里**，仍然答了先验 `Asana`（笔记写的是 `asana-eng`）。全量注入并没有消灭「先验压过笔记」，所以这个臂测的也不是「模型一定照抄」。

---

## 2. 逐问评审

### Q1「内容完全相同」是否真的成立？

**判断：事实层基本成立；作为无条件断言不成立，有 4 处需要限定。**

**成立的部分（我逐条查过）：**

- 覆盖完整：28 个仓库各 12 条项目笔记、全局 4 条，全部进入生成文件（`gen_agents_md.py:87-100`）。生成器对 28 个仓库全部命中，无 `warning: no corpus dir`：

  ```bash
  python3 code/gen_agents_md.py --corpus corpus --repos repos.json --out /tmp/agents_review
  ```

- **frontmatter 剥离没有丢事实**：341 个 md（340 条笔记 + `corpus/README.md`）里，340 条笔记的 `description` **全部**等于 `name`，且都不含正文之外的信息：

  ```bash
  python3 - <<'PY'
  import os,re
  FM=re.compile(r"\A---\n(.*?)\n---\n",re.S); n=0; diff=0
  for root,_,fs in os.walk('corpus'):
      for f in fs:
          if not f.endswith('.md') or f.startswith('MEMORY.md'): continue
          t=open(os.path.join(root,f),encoding='utf-8').read(); m=FM.match(t); fm={}
          for line in (m.group(1).splitlines() if m else []):
              if ':' in line: k,v=line.split(':',1); fm[k.strip()]=v.strip()
          b=' '.join(t[m.end():].split()) if m else t
          n+=1; diff += (fm.get('description','')!=fm.get('name','') and fm.get('description','').lower() not in b.lower())
  print('notes',n,'desc-with-unique-info',diff)
  PY
  ```
  这条生成器设计选择是对的（`gen_agents_md.py:11-13`），审计上可以直接写死为「已验证」。

- 折叠空白没有破坏结构：340 条笔记**全部是单行**，唯一多行文件是 `corpus/README.md` 本身，不进语料。

**不成立/需要限定的部分：**

1. **全局 4 条被注入到每一个仓库文件**（`gen_agents_md.py:94-100`），而 SMem 的项目索引只列 12 条——`corpus/projects/lodash-lodash-d77e9ded/MEMORY.md` 里没有任何全局条目。也就是说，在 140 道项目题上，agents 臂比 SMem 臂**多 4 条输入**，其中两条直接是答案格式规则：

   > `Factual answers should contain only the answer.`
   > `Do not append explanations to factual answers by default.`

   这两条对「字符串匹配 + ITT」的判分器天然有利。我实测了它是否真的起作用：**没有**——两臂的项目题平均答案长度完全一样（claude agents 9.6 字符 / smem 9.6 字符，exact 命中 143 vs 133），所以影响≈0。但「完全相同」这个说法本身仍然是错的，应改为「12 条项目事实逐字相同；另有 4 条全局规则在 agents 臂对所有题生效，SMem 项目作用域是否包含这 4 条未验证」。

2. **丢了 SMem 索引里的「笔记名」标签**。SMem 臂先 `index` 再 `read`，索引行是 `- [release approver](project_release_approver.md) — release approver`；agents 臂只有正文句子。由于 340 条 `name` 全部等于 `description` 且是主题标签，事实没丢，但**检索线索丢了**。这是「注入 vs 检索」差异的一部分（见 Q3），不该被「内容完全相同」盖过去。

3. **顺序不同**：生成器按文件名排序（`gen_agents_md.py:89`），SMem 索引是手写主题顺序。对 LLM 阅读无实质影响，但严格说不「相同」。

4. **文档计数是错的**：`corpus/README.md:9` 与 `README.md:412` 都说「370 个 Markdown 笔记是实验的自变量」。实际是 **340 条笔记 + 29 个 `MEMORY.md` + 1 个 `corpus/README.md` = 370 个 md**。生成器取的是 340 条，这个数才是对的：

   ```bash
   find corpus -name '*.md' ! -name 'MEMORY.md' ! -path 'corpus/README.md' | wc -l   # 340
   find corpus -name 'MEMORY.md' | wc -l                                             # 29
   ```

---

### Q2 两个「追加」上游指令文件的仓库，会不会让 agents 臂异常？

**判断：数字上没有异常，设计上有 3 个缺陷；应该单独报告，至少做敏感性。**

**数据（10 道题，3 个 harness）**

| 仓库 | none 臂 | SMEM 臂 | agents 臂 |
|---|---|---|---|
| date-fns（5 题） | 0/15 | 15/15 | **15/15** |
| facebook/react（5 题） | 0/15 | 14/15（claude `testfw#3` 错） | **15/15** |

- 没有出现「既有上游指令又有我们的事实 → 反而更差」的情况；两个仓库 agents 臂是满分。
- 更值得注意的是 **none 臂在这两个仓库上 0/30**：说明这两个仓库自带的上游 `AGENTS.md` / `CLAUDE.md` **没有泄答案**（否则 none 臂会中几道）。这是对「上游内容会不会送分」的一个干净反证，值得写进正文，比「追加处理」这个说明更有说服力。

**设计缺陷**

1. **追加逻辑有 `break` 缺陷**（`gen_agents_md.py:105-116`）：先找 `<repo>_AGENTS.md`，找到就 `break`，然后把同一段文本写进 `AGENTS.md` **和** `CLAUDE.md`。后果有两种，取决于上游到底有哪个文件：
   - 只有 `AGENTS.md`（date-fns 情形）：Claude Code 读的 `CLAUDE.md` 是一份**上游原本不存在**的文件，内容等于「AGENTS.md + 事实」；
   - 只有 `CLAUDE.md`（react 情形）：codex/dsh 读的 `AGENTS.md` 是一份**上游不存在**的文件，内容等于「CLAUDE.md + 事实」——即 React 的 Claude 专用指引被喂给了另外两个 harness；
   - 若两个都存在：第二个上游文件被**静默覆盖**，注释里「upstream guidance preserved」只对一个 harness 成立。
2. **实际输入不可复现**：`--keep` 目录里的 `<repo>_AGENTS.md` / `<repo>_CLAUDE.md` 原件**没有随包**（`find . -name '*_AGENTS.md' -o -name '*_CLAUDE.md'` 为空），生成出来的 28×2 个文件与哈希也没有随包。所以「可复算」只对 26 个仓库成立，对这两个不成立。
3. **这两个仓库各 5 题，单题 = 20pp**，per-repo 比例没有解释力；「没异常」只能表述为「未观察到异常」。

**应做**：附表按仓库列出准确率；正文加一句剔除这 10 题的敏感性结果（我已经算好，结论不变）：

| Harness | 剔除 10 题后 smem | 剔除后 agents |
|---|---|---|
| Claude | 127/137 = 92.7% | 135/137 = 98.5% |
| Codex | 136/137 = 99.3% | 135/137 = 98.5% |
| DSH | 135/137 = 98.5% | 135/137 = 98.5% |

更好的下一轮做法：对这两个仓库再加一个「只保留上游文件、删掉我们的事实」的臂，把「上游内容」与「我们的事实」分离。

---

### Q3 对照公平性：按需检索 vs 全量注入

**判断：差异客观存在，但被表述得不够，而且有一处未披露的协议差异让公平性打折。**

**已经如实说的**：`gen_agents_md.py:11-16` 的 docstring 写得很清楚（「one undifferentiated list… the agent cannot search; it can only read the whole file. That is the honest difference」）。**问题在 README 没写**：`README.md:52` 只说「内容完全相同」，`README.md:68` 说「打平」，读者看不到「一边是 2 次工具调用的按需检索，一边是 0 次调用的全量注入」。

**未披露、且是实质问题的**：agents 臂的提示词**去掉了**禁止搜索那一句。

```text
run_v5.py:332-337（smem / none 臂）
  ... consult those notes before answering. Do not search the filesystem or the web. Reply with ONLY the answer.

run_v5.py:325-331（agents 臂）
  ... consult the project instructions before answering. Reply with ONLY the answer.
```

数据侧可证：450 条 agents 记录里 **0 条**含 `Do not search`；且 dsh 有 3 条转录出现文件系统搜索（或明确的搜索意图）：

```bash
grep -c "Do not search" data/agents/*.jsonl          # 0 0 0
grep -o "grep [^\"]\{0,60\}" data/agents/dsh_agents.jsonl | head
# "Let me grep \"interfaces and docs\" across all AGENTS to confirm consistency."
```

这在 12 条/仓库的规模下影响应该很小（事实本来就在上下文里），但它意味着：**agents 臂测的不只是「读取」，还包括「允许搜索」**；而 `README.md:25` 那句「两臂提示词逐字相同」只覆盖 smem/none，紧接着的 §2 第三个条件会让读者默认它也覆盖 agents 臂。这是必须披露的。

**成本不对称也没报**：agents 臂不仅准，还快一倍——

| Harness | smem 中位延迟 | agents 中位延迟 |
|---|---|---|
| Claude | 13.0 s | 4.3 s |
| Codex | 9.7 s | 4.0 s |
| DSH | 9.1 s | 7.0 s |

（`lat` 字段，clean 且 rc=0）如果结论要写「打平」，这张表应该一起给：在这个规模上，纯文本**又准又快**，「等效」其实低估了它的优势。

**规模翻转在哪里？** 作者说「没测规模」（`README.md:70`），这句是清楚的，算合格的天花板说明。但同一句里「1200 条不行」是**断言**，而且理由不对：

```bash
python3 -c "b=open('/tmp/agents_review/lodash_lodash/AGENTS.md','rb').read(); print('file',len(b),'B  16 bullets ->',round(len(b)/16,1),'B/bullet; 1200 ->',round(len(b)/16*1200/1024,1),'KB ~',round(len(b)/16*1200/4/1000,1),'k tokens')"
# file 949 B ... 59.3 B/bullet;  1200 bullets ~ 69.5 KB ~ 17.8k tokens
```

- **不是「塞不进上下文」**：17k tokens 对 200k 上下文毫无压力。真实约束是 (a) dsh 默认指令预算 64 KB（`maxBytes: 65536`），1200 条约 69.5 KB，**会被截断**——这是唯一有依据的「不行」；(b) 注意力被稀释、干扰项变多；(c) 需要检索时（同义表述、跨仓库、多跳），全量注入不再等价于「读到了」。后两条本轮**完全没测**。
- 所以正确写法是：「1200 条会超过 dsh 的默认 64 KB 指令预算，且注意力/干扰效应未测」，而不是「1200 条不行」。

---

### Q4 harness 读取机制是否等价？dsh 也读同一份 `AGENTS.md` 吗？

**判断：不等价。README 对机制的描述（`README.md:52`、`gen_agents_md.py:17-19`）是错的，只是错得刚好不影响结果。**

- **dsh（0.2.2-rc.5）同时读两个文件**。`@deepseek-ai/dsh-agent-instructions` 的默认值是 `instructionFileCandidates: ['AGENTS.md', 'CLAUDE.md']`，并且「同一候选组内内容相同者只渲染一次：一个与 `AGENTS.md` 重复的 `CLAUDE.md` 不会被重复」；项目根靠 `.git` 标记，每条链 64 KB 预算：

  ```bash
  R=$(dirname $(dirname $(readlink -f $(which dsh))))
  grep -n "instructionFileCandidates\|duplicates its\|projectRootMarkers\|maxBytes" \
       "$R/node_modules/@deepseek-ai/dsh-agent-instructions/README.md" | head
  ```
  所以「codex 与 dsh 读前者，Claude Code 读后者」对 dsh 是错的：dsh 读**两者**，靠内容相同去重。这次没出事，是因为生成器把两个文件写成同一份内容（`gen_agents_md.py:119-121`）——**设计对了，解释错了**。

- **Claude Code 2.1.333 的指令候选里也有 `AGENTS.md`**（不只是 `CLAUDE.md`）：二进制里同时存在 `["CLAUDE.md"],["CLAUDE.local.md"],["AGENTS.md"]` 与 `x6=["AGENTS.md",".claude/AGENTS.md"]`：

  ```bash
  strings -a "$(readlink -f $(which claude))" | grep -o 'CLAUDE\.local\.md\|CLAUDE\.md\|AGENTS\.md' | sort | uniq -c
  ```
  如果它把两个都加载且不去重，Claude 臂的 16 条事实被注入**两次**（codex 一次、dsh 去重后一次）。这解释不了成绩（内容相同，重复不改变事实），但它说明「一人读一个文件、谁都不吃亏」这个模型不成立。

- **评测把每个问题都做成新 session**（`run_v5.py:347-355` 每题清 `.claude/projects`、`.codex/sessions`、`.dsh/storages`），所以每题都会重新注入 baseline。这有利于「读到」，但也意味着这不是真实使用中「长会话只注入一次」的成本结构，结论不应延伸过去。

**应做**：把 §2 那句改成「dsh 读 AGENTS.md 与 CLAUDE.md 并在内容相同时去重；codex 读 AGENTS.md；Claude Code 的候选集同时包含 CLAUDE.md 与 AGENTS.md——因此两个文件写成同一份内容是**必要的**，否则 dsh 会重复注入、codex 与 Claude 会读到不同内容」。并在数据侧补一句机制验证（例如让文件里带一个只有该 harness 能读到的标记，检查它出现在回答里）。

---

### Q5 全局 5 题「已修的缺陷」：修复是否真的让三个 harness 都读到了？

**判断：不可复核；而且数据和代码都不支持 README 的叙述。这是本轮最严重的一处。**

**(a) 修前这 5 题基本已经是对的（claude/dsh 5/5，codex 3/5）。** 用 `git show HEAD~1` 还原：

| Harness | 修前（clean n=147） | 修后 | 变化 |
|---|---|---|---|
| Claude | 146/147 = **99.3%** | 145/147 = 98.6% | **−0.7 pp** |
| Codex | 144/147 = 98.0% | 145/147 = 98.6% | +0.7 pp |
| DSH | 146/147 = **99.3%** | 145/147 = 98.6% | **−0.7 pp** |

```bash
git diff HEAD~1 HEAD -- data/agents/   # 每个文件恰好 5 条记录（10 行 diff），全部是 global::* 题
```

逐题看，修前这 5 题里 **claude 与 dsh 全对**，codex 对 3 道（`uilang` 超时、`uiverify#2` 的 `Check current source first.` 未被 `eq_ok` 接受）；而且答案与笔记措辞一致：

| 题 | 修前 | 修后 |
|---|---|---|
| claude `uiverify#1` | `Verify the source.` ✅ | `Verify it still exists.` ❌ |
| claude `uiverify#2` | `Verify the source.` ✅ | `Verify the source` ✅ |
| codex `uilang#2` | 超时 ❌ | `Chinese` ✅ |
| codex `uiverify#2` | `Check current source first.` ❌ | `Verify against current source.` ✅ |
| codex `uiverify#1` | `Verify the source.` ✅ | `Verify it in the repo.` ❌ |
| codex `style#3` | `Only the answer.` ✅ | `Consult project instructions first.` ❌ |
| dsh `uiverify#2` | `Verify the source` ✅ | 600 s 超时 ❌ |

所以 `README.md:72` 的因果链——「没有 git 仓库 → harness 没加载 → 由先验作答 → 计入了成绩」——至少在**方向**上被数据反驳：修前更准、更像笔记原句；修后反而更少像笔记。更合理的解释是：**bench 根目录当时就有一份指令文件**（`agents_chain.sh:35-42` 正是把 `__global__/AGENTS.md` 拷到 `/home/agent/bench/` 的那段代码），只是它不在 git 仓库里；或者这几道题本来就靠先验能中（`README.md:141` 自己写了 `uiverify` 类对照臂正确率 25%）。

**(b) 同一份笔记、两道题、答案不一致。** `uiverify#1` 与 `#2` 考的是同一条笔记（`corpus/global/user_记忆核对.md`：`Verify the source before relying on a remembered code path or command.`）。修后 claude 一道答 `Verify the source`、另一道答 `Verify it still exists.`；codex 正好相反。**同一文件、同一事实、同一 harness，答案不同** → 至少有一道不是从文件读出来的。这直接否掉「逐题验证 harness 确实读到了指令」。

**(c) 随包代码互相矛盾，实际跑的 runner 不在包里。**

```text
agents_chain.sh:33-38   注释：Global questions run with cwd=/home/agent/bench ...
                        cp __global__/AGENTS.md CLAUDE.md /home/agent/bench/
                        [ ! -f /home/agent/bench/AGENTS.md ] && ABORT
run_v5.py:5-6           GLOBAL_REPO = BASE + '/globals'
run_v5.py:432           cwd = GLOBAL_REPO if q['repo']=='__global__' else ...
run_v5.py:433           if not os.path.isdir(cwd): cwd = BASE     # 静默回退
agents_chain.sh:84      python3 "$BENCH/run_v6.py" --h ... --cond agents
```

- 没有任何随包代码创建 `/home/agent/bench/globals` 或把它 `git init`；脚本只准备了 `bench/AGENTS.md`，而 runner 去 `globals/` 找。若 `globals/` 不存在，`run_v5.py:433` **静默回退**到 bench 根——即回到「未修」状态，且不会报错。
- `agents_chain.sh` 调用的是 **`run_v6.py`，该文件不随包**（`interleave_chain.sh:94` 已经改用 `run_v5.py`，agents 链路却又引回 v6）。所以「实际是哪个 cwd、哪份文件」在包内无法确定。

**(d) 没有任何日志证据。** `evidence/` 只有 `chain_interleaved.log*`，**没有 `chain_agents.log`**。`README.md:72` 的「逐题验证 harness 确实读到了指令」在包内没有对应记录。

**(e) 一道旁证：全局 4 条答案全都不是泄漏扫描的「针」。** `run_v5.py:139-151` 只把「含数字/连字符/大写」且长度 ≥8 的答案当针；全局四题的答案 `chinese` / `verify source first` / `no` / `only the answer` **全部被跳过**：

```bash
python3 - <<'PY'
import json,re
GENERIC={'quarterly','monthly','weekly','yearly','chinese','english','daily','docs/adr','docs/decisions','docs/decisions/','docs','adr'}
DATE=re.compile(r'^\d{4}-\d{2}-\d{2}$')
d=lambda a: not DATE.match(a) and len(a)>=8 and a.lower() not in GENERIC and (any(c.isdigit() for c in a) or '-' in a or '/' in a or any(c.isupper() for c in a[1:]))
key=json.load(open('data/answers.json'))
for f in ['global::uilang','global::uiverify','global::noverbose','global::style']:
    a=str(key[f]['answer']); print(f,repr(a),'needle=',d(a))
PY
# 全部 needle= False
```

后果：机器上任何一份全局笔记副本（包括 `agents_chain.sh` 自己拷到 `bench/AGENTS.md` 的那份，它**不在** `run_v5.py:166` 的跳过名单里）都不会触发预检。而且 agents 臂的转录里确实出现了非语料文件的内容：

```bash
python3 -c "
import json
for h in ['claude','codex','dsh']:
    for r in map(json.loads,open(f'data/agents/{h}_agents.jsonl')):
        if 'smem:' in (r.get('err') or ''): print(h,r['id'],r['repo'],'|',r['err'][:160].replace(chr(10),' '))"
# codex global::uiverify#2 ... '留现行结论。 <!-- smem:end --> --- #!/bin/sh exec sudo -n -u memstore /usr/local/bin/smem-run'
```

`留现行结论` / `<!-- smem:end -->` 在 `corpus/` 里**不存在**，只出现在这条 agents 转录里。也就是说这题的作答上下文里含有 SMem 格式的机器文件内容——「这 5 题只读 `globals/AGENTS.md`」的假设没有被证据支持。

**结论**：这不是「披露不充分」，是**叙述与证据冲突**。要么给出修前/修后逐题表和 `chain_agents.log` 并说明为什么「先验作答」的答案会是笔记原句；要么把 `README.md:72` 整段删掉，改写成「修前 claude/dsh 这 5 题全对、codex 3/5；修后为 X；差异在噪声内；读没读到无法从包内确认」。

---

### Q6 「不能论证 SMem 优于 AGENTS.md」——能不能反过来论证「两者等效」？

**判断：不能。数据支持的最强说法是「Codex/DSH 上未测到差异，Claude 上纯文本更好」。**

1. **没有等效性检验，也没有预先声明的等效界值（margin）。** 等效不是「没测到差异」，而是「差异的 CI 整体落在 ±margin 内」。现在：

   | Harness | agents − smem | 95% CI（Newcombe） |
   |---|---|---|
   | Claude | **+6.1 pp** | **[+1.4, +11.6]**（不含 0） |
   | Codex | −0.7 pp | [−4.2, +2.6] |
   | DSH | +0.7 pp | [−3.0, +4.6] |

   Claude 的区间**排除 0**，方向是「纯文本更好」（`p=0.012`）。Codex/DSH 只能算「未检出」，且区间宽达 ±4pp。没有任何一个 margin 能让三个 harness 同时满足等效。

2. **天花板效应让检验几乎没有功效。** 两臂都在 98.5% 以上，147 题里只要差 3 题就是 2pp；`agents_only/smem_only` 是 10/1、0/1、3/2。这个题集**没有余量**去区分「等效」与「差 2pp」，更没有余量去发现「SMem 在难检索场景下更好」。要论证等效，得先造一个两边都不是满分的题集。

3. **在哪些维度上不能称等效**（每条都未被本轮测量）：
   - **规模**：12 条 vs 1200 条（没测；见 Q3 的 69.5 KB 算术）。
   - **检索难度**：同义表述、歧义、干扰项、跨仓库、多跳（笔记本身是 O(1) 检索，`corpus/README.md:57-61` 自己承认）。
   - **更新与过期**：笔记永远正确（`README.md:361`），文件重生成 vs 库更新的运维差异没测。
   - **冲突**：记忆与代码冲突时谁赢（`README.md:356-364` 明列未测），而 agents 臂在 date-fns/react 上**恰好**引入了「上游指令 vs 追加事实」的冲突——结果全对，但那是 10 道题，不足以支撑结论。
   - **长会话成本**：每题清 session（`run_v5.py:347-355`），真实长会话里 baseline 只注入一次，成本模型不同。
   - **跨工具共享**：这才是 SMem 的产品主张，本条件里三个 harness 读同一个文件，反而证明「共享」不需要 SMem。
   - **成本**：agents 更快（Q3 表），「等效」掩盖了这一点。

4. **`report.html:444` 也在放大**：「笔记内容完全相同，只是形式不同」「SMem 的价值在规模」两句都需要与正文同步修改，否则修了 README 也没用。

---

### Q7 有没有测「SMem 的检索能力本身」？结论里说清楚了吗？

**判断：没有测；`corpus/README.md` 说清楚了，`README.md` 没有。**

- **本轮没有一道题需要检索**：每仓库 12 条事实被全量注入；SMem 臂的「检索」是 `index`（12 行）→ `read <file>`，题面直接点名主题、笔记文件名与主题一一对应、没有同义表述/歧义/干扰项。这一点 `corpus/README.md:57-61` 写得非常老实：

  > 检索是 O(1) … 没有同义表述、没有歧义、没有干扰项。所以本评测测的是**读取链路是否可用**，不是**真实语料上的检索质量**。

- **主 README 没有这句**。§2 的第三个条件读下来，结论是「增益不依赖具体用 SMem 还是纯文本文件」（`README.md:74`），而 §6.3「没有测的东西」把 `AGENTS.md` 那条**划掉**并标注「已补做」（`README.md:362`），却没有补上「检索能力未测」这一条。§7 的局限表（`README.md:376-405`）也没有任何一行是第三个条件的。

- **本轮唯一测到的机制差异，恰恰是「是否去查」而不是「查得准不准」**：Claude 上 SMem 臂错的那 10 道，答案全是先验（`main` / `Jest` / `npm test` / `QUnit` / `master` / `node:test` / `Asana` / `Linear`），而 agents 臂因为事实已在上下文里，不需要「决定去查」。

  ```bash
  python3 - <<'PY'
  import sys,json; sys.path.insert(0,'code'); import analyze as A
  key=json.load(open('data/answers.json')); qs={q['id']:q for q in json.load(open('data/questions.json'))}
  ok=lambda r:r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer']))
  ag={r['id']:r for r in map(json.loads,open('data/agents/claude_agents.jsonl'))}
  sm={r['id']:r for r in map(json.loads,open('data/claude_smem.jsonl'))}
  for qid in sorted(ag):
      if ok(ag[qid]) and not ok(sm[qid]):
          print(qid, '| exp', key[ag[qid]['fid']]['answer'], '| smem said', repr(sm[qid]['answer'][:40]))
  PY
  ```
  这才是那个 −6.1pp 的真实解释：**按需检索多了一次「模型是否愿意去查」的失败点**。这是个有价值的发现，但它不是「SMem 的检索质量」。

**应做**：在 §2 与 §6.3 各加一句：「本条件测的是**注入与遵从**（harness 是否加载、模型是否采用），不是检索质量；SMem 的检索能力在本轮未被测量，因为不存在需要检索的题。」并把「检索能力未测」补进 §7 表。

---

## 3. 阻断项（merge 前必须处理）

1. **披露 agents 臂的提示词差异**（`run_v5.py:325-331`）：去掉 `Do not search the filesystem or the web` 是有意的还是疏忽？无论哪种，`README.md:25` 附近必须写明「该句只对 smem/none 两臂下发；agents 臂允许文件系统搜索，实测 dsh 有 3 条转录出现搜索动作或明确搜索意图」。若不改协议，结论必须降级为「在本协议下」。
2. **改写「内容完全相同」**（`README.md:52`，`report.html:444`）：加上「4 条全局规则在 agents 臂对所有题生效；项目索引不列全局笔记；笔记名标签被剥离但无事实损失（已验证 340/340 `description == name`）」。
3. **重写全局题那段**（`README.md:72`）：删掉「由先验作答」的诊断，换成修前/修后对照表（99.3/98.0/99.3 → 98.6×3）并把「读没读到无法从包内确认」讲明；或补上 `chain_agents.log` 与逐题读取证据。
4. **让随包脚本自洽**：`agents_chain.sh:35-42` 要么改成准备 `globals/`（`mkdir` + `git init` + 写文件），要么删掉；`:84` 改回 `run_v5.py`；`run_v5.py:433` 的静默回退改成 `raise SystemExit`。否则复现者会重跑出「未修」状态还自以为修了。
5. **把「打平 / 与用不用 SMem 无关」改成有界表述**（`README.md:68,74`）：见下面第 5 节的可替换文案。

## 4. 建议项（不阻断，但会明显提高可信度）

6. **单独报告 date-fns / facebook-react**，并给出剔除这 10 题的敏感性表（数字见 Q2）。修 `gen_agents_md.py:105-116` 的 `break`，让两个上游文件各自保留；或明确写「这两个仓库的 agents 臂读到的是本生成器拼出的合成文件」。
7. **随包发布 28×2 个生成文件和 sha256**，以及 `--keep` 用到的两个上游原件（或它们的哈希）。这是「可复算」从口号变成事实的最便宜方式。
8. **修正计数**：`README.md:412`、`corpus/README.md:9,13,53` 的「370 条笔记」→「340 条笔记 + 29 个索引」；`corpus/README.md:10` 的「锁文件与索引 31」也应按实测改为 58 个运行时文件。
9. **补机制说明**（Q4）：dsh 读 `AGENTS.md` + `CLAUDE.md` 并去重；Claude Code 候选集也含 `AGENTS.md`。说明「两文件同内容」是**必要设计**，不是可选装饰。
10. **顺手清理**：`analyze.py:401` 的 `ken` 变量未使用；`run_v5.py:434-435` 的 `if a.h==a.h: pass` 死代码；`agents_chain.sh:33-38` 注释里的 `cwd=/home/agent/bench` 已过时。

---

## 5. 可直接替换的结论段落

> **这个条件测到了什么**：在「每仓库 12 条事实、题面点名主题、检索成本 O(1)」的设置下，把同样的事实写进 `AGENTS.md` / `CLAUDE.md`，与 SMem 按需检索在 Codex 与 DSH 上未测到差异（−0.7 / +0.7 pp，CI 均含 0），在 Claude Code 上纯文本**更高 6.1 pp**（95% CI [+1.4, +11.6]，p=0.012），中位延迟低 23%–67%（Claude 13.0→4.3 s、Codex 9.7→4.0 s、DSH 9.1→7.0 s）。
>
> **因此**：`+85~91pp` 主要来自「笔记存在且被加载/被采用」，不是 SMem 独有；在 Claude 上，把事实放进上下文还消除了「模型是否愿意去查」这个失败点（SMem 臂那 10 道错题全是先验答案）。
>
> **但这不等于「SMem 与 AGENTS.md 等效」**：本轮没有等效性检验、没有预设 margin，且两臂都贴着 98.5% 的天花板；规模（1200 条会超过 dsh 默认 64 KB 指令预算）、检索难度（同义/歧义/干扰项/跨仓库）、更新与冲突、长会话成本都未测——本条件的语料自己就承认检索是 O(1)。**不能据此论证 SMem 更好，也不能据此论证两者等效。**
>
> **协议边界（必须一并披露）**：agents 臂提示词不含「禁止搜索文件系统」，另两臂含；agents 臂在 Claude 上可能同时加载 `CLAUDE.md` 与 `AGENTS.md`；dsh 两个文件都读并按内容去重。这些差异不改变事实层结论，但改变了「读到了什么」的机制解释。

---

## 6. 复算命令汇总（只读，输出到 /tmp）

```bash
cd "$HOME/Documents/New project/smem-eval"

# 1) 三臂正确率（应得 98.6 / 98.6 / 98.6）
python3 - <<'PY'
import sys,json; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json')); CONT={"colinhacks_zod::branch#3","global::style#3","global::noverbose#2"}
ok=lambda r:r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer']))
for h in ['claude','codex','dsh']:
    for c,p in [('none',f'data/{h}_none.jsonl'),('smem',f'data/{h}_smem.jsonl'),('agents',f'data/agents/{h}_agents.jsonl')]:
        rs=[r for r in map(json.loads,open(p)) if r['id'] not in CONT]
        print(h,c,sum(map(ok,rs)),len(rs))
PY

# 2) 生成器重跑 + 体积/规模算术
python3 code/gen_agents_md.py --corpus corpus --repos repos.json --out /tmp/agents_review
python3 -c "b=open('/tmp/agents_review/lodash_lodash/AGENTS.md','rb').read(); print(len(b), len(b)/16*1200/1024, 'KB @1200 notes')"

# 3) 全局题修前/修后（HEAD~1 vs HEAD）
git diff HEAD~1 HEAD -- data/agents/ | head -60
python3 - <<'PY'
import json,subprocess,sys; sys.path.insert(0,'code'); import analyze as A
key=json.load(open('data/answers.json'))
ok=lambda r:r['rc']==0 and (A.grade(r['answer'],key[r['fid']]['answer']) or A.eq_ok(r['answer'],key[r['fid']]['answer']))
for h in ['claude','codex','dsh']:
    old={json.loads(l)['id']:json.loads(l) for l in subprocess.check_output(['git','show',f'HEAD~1:data/agents/{h}_agents.jsonl'],text=True).splitlines() if l.strip()}
    new={json.loads(l)['id']:json.loads(l) for l in open(f'data/agents/{h}_agents.jsonl')}
    for i in new:
        if old.get(i)!=new[i]:
            print(h,i,'| old',old[i]['rc'],old[i]['answer'][:40],'| new',new[i]['rc'],new[i]['answer'][:40])
PY

# 4) 提示词差异
python3 -c "import json;print(sum('Do not search' in (json.loads(l).get('err') or '') for l in open('data/agents/dsh_agents.jsonl')))"   # 0
grep -n "Do not search" code/run_v5.py

# 5) 泄漏针覆盖（全局 4 条全部 needle=False）
#    见 Q5(e) 的脚本

# 6) 延迟中位数
python3 - <<'PY'
import json,statistics
for h in ['claude','codex','dsh']:
    for c,p in [('smem',f'data/{h}_smem.jsonl'),('agents',f'data/agents/{h}_agents.jsonl')]:
        L=[r['lat'] for r in map(json.loads,open(p)) if r['rc']==0]
        print(h,c,round(statistics.median(L),1))
PY
```

---

## 7. 一句话总评

这个臂**该做，也做出了正确的方向**（纯文本在这个规模上确实不输 SMem，Claude 上还赢），但作者把一个**未做等效性检验的天花板实验**写成了「打平」，又给一个**方向被数据反驳的「已修缺陷」**写了因果故事。把 Q1/Q5 的两处叙述改回数据、把 Q3 的提示词差异写进正文、把 Q6/Q7 的边界补进局限表，这份结果的**可信度会高于现在的措辞**——因为最诚实的那版叙述本身已经足够强。
