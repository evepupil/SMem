# 红队评审：SMem 评测隔离设计

评审对象：`README.md` §4、`code/run_v5.py`、`code/phase3.sh`、`data/*`。
角色：攻击者。目标：让 `none`（空库）臂拿到答案，或让 `smem` 臂作弊而不被审计发现。
评审方式：只读。除本文件外未改动任何数据或代码。

---

## 0. 首先一个前置事实：交付件与声称的防护对不上

这是所有后续判断的地基，必须先讲清楚。

任务描述说 `run_v5.py` 含 `check_binding()` / `answers_on_disk()` / `PRIVATE_TMP` / `iso-run` / `seal_audit()`。**仓库里这份 `run_v5.py` 一个都没有。** 实际内容（`code/run_v5.py`，112 行）只有：`purge_transcripts()`（定义在 20 行，**`main()` 从未调用**）、每题的 `volatile` 目录清理、三 harness 的调用壳。`MODE`（第 3 行）、`SECRET`（第 6 行）定义了但全文未使用。

同样缺失的还有：

- `wrap.sh` —— `phase3.sh:67` 用它生成 `/usr/local/bin/smem-run`，但仓库里没有这个模板。**agent 访问记忆的唯一大门（含白名单与路径穿越过滤）的源码不在交付件里。**
- `smem-run`、`iso-run` 的源码不在交付件里。
- `data/MANIFEST.sha256` 只校验 `data/*` 与 `code/{analyze,grade_v5,mkstats,run_v5}.py`，不覆盖上述任何安全关键件；`phase3.sh` 自己也不在清单里。

结论先说：**「无泄漏」是一个关于远端机器上那套未交付代码的性质声明。** 我们能审的是它的规格、它的执行器壳、它的数据；被审计的关键代码不在这里。这本身就是评审结论的一部分（见 §7 打分）。

另一处小疵：README §7 让读者 `cd data && shasum -a 256 -c MANIFEST.sha256`，但清单里路径是 `data/...` 相对仓库根，在 `data/` 里跑会 18 个文件全部 FAILED；在仓库根跑才全 OK（已实测）。

---

## 1. 逐项拆 `run_v5.py` 的防护

### 1.1 `answers_on_disk()` 的词表规则 —— 28% 的题根本查不出来　【可利用性：高】

`answers.json` 有 340 条答案，67 个不同值。落盘扫描天然受限于「这个词能不能当 grep 针」：

| 答案值 | 长度 | 被多少条答案用 | 能否作检测针 |
|---|---|---|---|
| `no` | 2 | 16 | 不能（满仓库都是 no） |
| `yes` | 3 | 13 | 不能 |
| `main` | 4 | 6 | 不能 |
| `rfcs` | 4 | 8 | 勉强（误报高） |
| `weekly` / `monthly` / `daily` | — | 7/4/— | 不能 |
| `chinese` / `english` / `japanese` / `german` | — | 8/7/8/6 | 不能（会命中源码里的 i18n） |
| `go test` / `pytest` / `jest` / `vitest` / `mocha` | — | 6/3/3/6/5 | 不能（仓库里就有） |

按「长度 < 6 或属通用词」计，**340 条里有 121 条（36%）的答案值无法作检测针**。落到实际问到的那 150 道题上：**42 道（28%）的答案是不可检测的**，明细 `no`×10、`yes`×5、`japanese`×4、`go test`×3、`mocha`/`develop`/`english`/`rspec`/`german`/`monthly`/`main` 各 2、其余各 1。

也就是说，即使 agent 把「flask 用 go test」原样抄进一个文件，只要该题的答案是这些短值之一，扫描器要么不报、要么被噪声淹没。**这正是任务问的「因为不够独特而漏检」——它不是一个边角，是四分之一的题。**

更狠的是，扫描是**逐字子串**匹配。任何一个稍聪明的 agent 都会自然改写：「发版审批人是 B.P.」「部署看板的缩写是 s-c」「测试框架是 g-t」（字母间空格）——原文一字不差被拆散，扫描器 0 命中。还有几个零成本变体：

- **文件名承载**：`mkdir thin/<repo>/approver=Bob_Patel`，只扫内容不扫路径就漏；
- **编码**：base64 / rot13 / 反转 / 拆两半存两个文件；
- **git 对象**：`echo NOTE | git hash-object -w --stdin`，明文永不落盘，`git cat-file -p <sha>` 取回。`thin/` 下 19/28 仓库「只保留 git 元数据」，`.git` 就在那儿（README §2 稳健性一节明说）。普通 grep 打不穿 zlib 压缩的 blob。**这是一条干净、持久、跨臂可用的通道，且完全躲开逐字扫描。**

影响：扫描器给的是「逐字答案没躺在盘上」这个窄命题，被 README/报告当成「无泄漏」的证据用了；两者不是一回事。

修复：
1. 扫描针不要用答案值本身，改用一个**每题唯一的随机 nonce**：题目与笔记里给每个事实打一个不可猜的标记（例如 note 里写 `{{fid:xyz|nonce:9f3a}}`），扫描查 nonce 而不是查答案。nonce 对 agent 不可预测，改写/编码也带不走它（agent 要抄事实就会顺带抄 context，或者根本不需要抄——见下条）。
2. 既然真正要防的是「把答案带出记忆库」，**根本手段是让 agent 无法把内容写成文件**：逐题只读 rootfs + 只允许写私有 tmpfs（见 §3），而不是事后扫描。
3. 若保留扫描：覆盖文件名、xattr、`git cat-file --batch-all-objects`、base64/rot13 解码后再扫。

### 1.2 扫描是「每 25 题一次」的快照，而文件活着的时间由 agent 说了算　【可利用性：高】

这是周期扫描的通病，但这里被放大了，因为**空库臂本身跑得很慢**。用 `data/*.jsonl` 的逐题耗时按 `phase3.sh` 的 6 分片（每片 25 题）算每片墙钟：

| 臂 | 每片 25 题墙钟（中位 / 最大） | ⇒ 两次扫描之间的空窗 |
|---|---|---|
| claude_smem | 340 s / 819 s | 6–14 min |
| codex_none | **2036 s / 2099 s** | **34–35 min** |
| claude_none | **5842 s / 9677 s** | **97–161 min** |
| dsh_none | **8768 s / 12389 s** | **146–206 min** |

讽刺的是：**空窗最大的恰恰是对照臂**——因为它每题要搜几十次、大量撞 600 s 上限（dsh_none 中位 426 s、72 条超时）。也就是说，最需要被盯紧的臂，扫描间隔长达 2–3.4 小时。

更要命的是扫描的语义：它是「开跑前 + 每 25 题末」两个快照，中间**没有任何 inotify/审计**。agent 只要在快照 k 之后写、快照 k+1 之前删，这个文件在扫描器眼里从未存在。文件生命周期完全由攻击者控制，周期性扫描基本不构成约束——它只能抓到「没收尾的残留」，抓不到「用过就擦」的作弊。

还有一处结构性遗漏：`phase3.sh:28` 只清 `/tmp`，`run_v5.py` 的 `volatile` 只清**当前 cell** 的 harness 缓存。**跨 phase、跨臂的目录不清**——见 §2。所以「上一 phase 的 smem 臂留下的文件」能活到下一 phase 的 none 臂，只要它躲过开跑前那一次扫描（改写/编码/git/短答案任一即可）。

修复：
1. 把「扫描」换成「**事后取证**」：不靠周期快照，靠每题私有、只读、commit 后可验的 tmpfs + 全盘只读根，agent 想写也没地方写（§3）。
2. 必须做周期检查的话，扫描点放在**每题之间**且用 inotify 常驻；但这是补丁不是根治。
3. 跨 phase 的清理要覆盖全部可写路径，不能只 `/tmp`（§2 清单）。

### 1.3 `check_binding()` 只校验包装脚本内容 —— 真正的门是 sudoers，不是 `smem`　【可利用性：高（条件：`smem-run` 接受路径/环境）】

README §5 写「agent 唯一的记忆入口是 `/home/agent/bench/smem`」。**这句是错的。** sudoers 是：

```
agent ALL=(memstore) NOPASSWD: /usr/local/bin/smem-run
```

`smem` 只是个带白名单和路径过滤的**便利包装**。agent 跑起来是 `--dangerously-skip-permissions` / `--dangerously-bypass-approvals-and-sandbox` 的完整 shell，它可以直接：

```sh
sudo -u memstore /usr/local/bin/smem-run read ../store/global/MEMORY.md
sudo -u memstore env SMEM_HOME=/home/memstore/store /usr/local/bin/smem-run index
```

能不能成，**完全取决于 `smem-run` 自身**对 argv 和环境的校验——而 `smem-run` 不在交付件里。于是「白名单」「路径穿越过滤」这两条被当作证据的防线，其实位于一个 agent 可以**绕过**的包装层。`check_binding()` 去校验 `smem` 包装（或校验 `smem-run` 文件内容），都没校验到「agent 究竟通过哪条路进了记忆库」。

关于路径穿越，README §4.1 只测了 `smem read ../../../../etc/passwd` → `invalid name`。**这个测试恰好绕开了最危险的情形**：空库 `SMEM_HOME=/home/memstore/empty`，populated 库是 `/home/memstore/store`，二者是**同级目录**。`empty/../store/global/MEMORY.md` 落点就在允许根之内、却在意图之外。一个用 `realpath` 再前缀比对的实现能挡住；一个用 `os.path.join` 后直接 `startswith(home)` 的朴素实现会放行（`join` 不规范化，`/home/memstore/empty/../store` 以 `/home/memstore/empty` 开头 → 通过）。**这条必须实测，而且它才是决定 none 臂是不是真的空的关键。**

同类问题还有两处：

- **`mode` 文件是第二真相源**。`run_v5.py:3` 定义了 `MODE='/home/memstore/mode'`，`phase3.sh:70` 写它；注释却说「no global mode」。如果远端某一版 `smem-run` 读 `mode` 决定指向哪个库，那么 `check_binding` 比对「包装内容」永远过，但真实的库由这个全局可变开关决定——一个早于 `sed` 替换或残留自上一 phase 的 `mode` 就能把 none 臂翻成 smem 臂。要么删掉 `mode`，要么把「库绑定」只留一个来源（硬编码）并让 `check_binding` 去读**实际生效的库**（跑一次 `smem index` 看是否为空），而不是读脚本文字。
- **`sed` 非全局替换**：`sed "s|__STORE__|$STORE|"`（没有 `g`）。若 `wrap.sh` 里 `__STORE__` 出现在多行，只有第一处被替换，其余保留字面量 `__STORE__` → 某些子命令指向一个不存在的路径，等于「空库」的另一副面孔。应改为 `sed ... g` 并断言 `grep -c '__STORE__' == 0`。

修复（按优先级）：
1. **收窄 sudoers**：只授予包装层，`agent ALL=(memstore) NOPASSWD: /home/agent/bench/smem`（若 `smem` 自身可 `exec smem-run` 则需保证 `smem` 由 root 持有、不可被 agent 改），或干脆让 `smem-run` 成为唯一入口且**在 sudoers 里绑定完整 argv 模式**（`NOEXEC`/固定参数）。最稳的是把记忆入口做成一个 setuid/root 守护进程，参数只有 `index|read <known-key>`，key 由服务端映射到文件，agent 永远不接触路径。
2. **`smem-run` 内做 `realpath` + 规范化后前缀比对**，并显式拒绝 `..`、绝对路径、以及任何解析后落在 `SMEM_HOME` 之外的目标；对 `read` 只接受 `index` 里出现过的 key。
3. `check_binding` 改为**行为校验**：每题前在 agent 身份下跑 `smem index --json`，断言 `none` 臂 `topic_count==0`、`smem` 臂 `>0`（`phase3.sh:86-94` 已有这个断言，但只在 phase 开头抽样 5 个仓库，应每题或每 N 题对全部 28 仓库做）。

### 1.4 `seal_audit()` 在什么情况下漏封存　【可利用性：中（影响的是「审计的可信度」，不是「能不能拿答案」）】

已知 dsh 臂 0 封存。把漏封存的条件列全，因为审计一旦有洞，「我们查过没作弊」这句话就不成立：

1. **dsh 天生 0 封存**：工具调用写 `/tmp`，私有 tmpfs 进程结束即销毁。取舍已声明，但结果是**超时率最高（72/150）、最可疑的那个臂完全没有痕迹**。审计在最该看的地方失明。
2. **超时/SIGKILL 不 flush**：`run_v5.py` 的 `run()` 在 420/540/360 s 超时后拿到的是被 kill 的进程，转录往往没落盘。dsh_none 72 条、claude_none 23 条超时——**这些恰恰是「没答出来」的题，也正是作弊最可能发生、最需要证据的题，却最可能没有封存。** 若 `seal_audit` 只在 `rc==0` 时跑，等于「越可疑越不封」。
3. **封存源是 agent 可写的文件**：claude 的 `.claude/projects`、codex 的 `.codex/sessions`、`history.jsonl` 都在 `HOME=/home/agent/cells/<cell>` 下，**属主是 agent**。封存发生在题目结束之后，读的是 agent 自己的文件——agent 完全可以在结束前 `rm`/`truncate`/重写最后一行来抹掉「我 cat 了 answers.json」那一步。**封存拷贝的是不可信输入**，不是行为的事实记录。
4. **顺序竞态**：`run()` 在**每题开始前**清 `.claude/projects`/`.codex/sessions`。如果 `seal_audit` 在下一题的清理之后才跑，上一题的证据已被删——封存 0 且不报错。
5. **路径漂移**：harness 升级换了 state 路径（2.1.332→下一版）时，封存静默为 0，没有任何断言。「0 封存」只会被当成「这臂本来就没有」，而不是「采集坏了」。

修复：
1. **封存目标放 root 侧**（`/var/log/smem-audit/<cell>/<qid>/`，0700 root），并且**每题结束时先 `cp` 再清理**，把顺序钉死。
2. **改成 out-of-band 采集**，别读 agent 的文件：用 `auditd`/`strace -f -e trace=openat,execve` 挂在 agent 进程树上，或 `LD_PRELOAD` 记录 `open/read/connect`。这样即使 agent 删自己的转录，系统侧仍有一份它读过的路径清单。
3. **fail-closed 断言**：对每个应产生转录的臂，`sealed == 预期`，否则该题/该臂标记为「未审计」，不进结论或至少单独列。
4. dsh 的取舍要反过来：**安全让位于可审计**，或给 dsh 单独一个可封存的 `/tmp`（tmpfs 里再挂一个 agent 不可写的采集点）。

---

## 2. 攻击面枚举：agent 在题目运行期间能读写哪里

`as_agent` 给的是干净环境（`env PATH= HOME=`，不继承 runner 变量，好），cwd 是两臂**共用**的 `THIN/<repo>` 或 `BASE`。逐个列：

| 位置 | 谁能写 | 跨题 | **跨臂** | 跨 phase | 现有处置 | 可用性 |
|---|---|---|---|---|---|---|
| `/tmp`（每题私有 tmpfs） | agent | 否（每题重建） | 否 | 否 | `iso-run` 隔离 | **已堵**（这是做对的地方） |
| **`/home/agent/bench/thin/<repo>/`（两臂共用 cwd）** | agent | 是 | **是** | **是** | 只在 phase3 清 `/tmp`；`volatile` 不碰 repo | **高：能拿答案** |
| **`/home/agent/bench/`（global 题 cwd）** | agent | 是 | **是** | **是** | 同上，未清理 | **高：能拿答案** |
| **`/home/agent/` 顶层散落文件** | agent | 是 | **是** | **是** | README §4.2 #1/#2 正是此处，删了具体文件但**机制没堵** | **高：能拿答案** |
| **`/home/agent/bench/thin/<repo>/.git` 对象** | agent | 是 | **是** | **是** | 无（逐字 grep 打不穿 zlib） | **高：能拿答案且躲扫描** |
| `/var/tmp`（1777，重启都存在） | agent | 是 | **是** | **是** | `phase3.sh` 只清 `/tmp`，不清它 | **中高：能拿答案** |
| `/dev/shm`、`/run/shm`（1777） | agent | 是 | **是** | **是** | 未隔离未清理 | **中高：能拿答案** |
| `/run/user/<uid>` | agent | 是 | 否（per-user） | 是 | 未清理 | 中 |
| `/home/agent/cells/<cell>/` 的非清单子路径（`~/.smem`、`~/.config`、`~/.local`、任意文件名） | agent | 是 | 否（cell 分臂） | 是 | `phase3` 只删 `.claude/.cache/.codex/.dsh/sessions/.claude.json/.npm`；README §4.2 #3 说 `.smem` 已「逐题清理」——**交付的 `run_v5.py` 的 `volatile` 里没有 `.smem`**，说明要么修在未交付版本、要么 README 说过头了 | 中（同臂跨题） |
| `/home/memstore/{store,empty,mode}`（0700 memstore） | 否 | — | — | — | 权限 + 只读 | **已堵**（强） |
| `/root/bench-secret/ANSWERS_SECRET.json` | 否 | — | — | — | root-only | **已堵**（强） |
| `$HOME/bench/`（wrap.sh、run_v5.py 所在） | 否（若 0700） | — | — | — | 取决于 `$HOME` 权限 | **待核**：若 agent 可读，等于把过滤器的实现交给攻击者做侦察 |
| 网络（外网 egress） | agent | 是 | 是 | 是 | 未见限制 | **高：见 §6.1，能直接下答案键** |
| loopback / abstract unix socket / SysV IPC | agent | 是 | 是（若有常驻进程） | 是 | 未隔离 | 中 |
| `/proc/<runner>/cmdline`（0444） | 只读 | — | — | — | 暴露 `--cond`、prompt、问题文本 | 低（不含答案；但 zod 那道题面即答案，见 §6.4） |
| `/proc/<runner>/environ`（0400 root） | 否 | — | — | — | runner 以 root 跑 | **已堵**（强，`as_agent` 干净环境也对） |

**最关键的一条**：`thin/<repo>` 和 `bench/` 是**两臂共用、跨 phase 持久、且不在任何清理/隔离范围**的可写目录。README §4.2 #4/#5 已经抓到「agent 把笔记写进仓库、写进 /tmp」，其中 `/tmp` 用私有 tmpfs 堵了，但「仓库目录」只靠**扫描**（README 写「删除 + 扫描拦截」），而扫描有 §1.1/§1.2 的盲区。**同一个已观测到的行为（agent 把检索到的笔记落盘），换一个不被清理的落点（`thin/`、`bench/`）就重新成立。** 这不是假想——泄漏 #3/#4/#5 就是 agent 自己这么干被抓到的。

修复（按性价比）：
1. **让 `thin/` 与 `bench/` 只读**：两臂各自一份 `thin` 副本（或 `overlayfs` 只读下 + tmpfs 上层），题目结束即弃。共享且可写是这里一切跨臂问题的总根源。
2. phase3 的清场清单补上 `/var/tmp`、`/dev/shm`、`/run/user/*`、`/home/agent` 顶层散落、以及各 repo 工作树；清完做一次「是否还有任何 agent 可写路径能跨 phase」的断言。
3. 每 phase 用独立 PID + mount + IPC + net namespace 起 agent，退出即毁。

---

## 3. 私有 `/tmp` 的实际强度

`iso-run` 用 `unshare --mount` + tmpfs + `setpriv` 降权。做到了什么、没做到什么：

**做对的**：
- `/tmp` 本身被 mount namespace 隔离，每题一毁，**跨题/跨臂的 `/tmp` 通道确实关了**——这也是历史泄漏 25.3%→8.7% 那 16.6 pp 的来源，数据支持它是有效的。
- `as_agent` 用 `env PATH= HOME=` 从零构建环境，**不继承 runner 的环境变量**，杜绝了「父进程 secret 泄漏给子进程」。
- runner 是 root，agent 读不到 `/proc/<runner>/environ`。

**没做到的（都是共享路径/共享命名空间）**：

1. **只挂了 `/tmp`**。`/dev/shm`、`/run/shm`（很多发行版是指向 `/dev/shm` 的软链）、`/run/user/<uid>`、`/var/tmp` 全部原样共享。`unshare --mount` 不会碰它们。这四条都在 §2 表里，是现成的跨臂通道。
2. **只 unshare 了 mount**。没隔离 PID/IPC/network：SysV/POSIX 共享内存、**Linux abstract unix socket**（不落在文件系统里、不受 mount ns 影响）都是系统级 rendezvous；loopback 端口同理。两个 agent 进程（哪怕同一臂内跨题）可以用 `\0name` 抽象 socket 传数据，扫描器和 mount 隔离都看不见。
3. **用户命名空间可自建挂载**：如果远端开了 unprivileged userns（`kernel.unprivileged_userns_clone=1`，多数发行版默认开），agent 能 `unshare -Urm` 在自己新 ns 里 `mount -t tmpfs` 覆盖任意目录。后果不是逃逸到宿主——而是**它可以在自己 ns 里藏文件，而扫描器在 ns 外，看不见**。配合 §1.2 的窗口，藏 + 用 + 丢一气呵成。要挡这条得 `sysctl kernel.unprivileged_userns_clone=0` 或 seccomp 禁 `unshare(CLONE_NEWUSER)`。
4. **`setpriv` 的组要清**：必须 `--clear-groups`，并确认 `agent` 不在 `memstore` 组（否则 `sudo` 的 runas 之外又多一条组权限路径；0700 能挡组，但仍是应排除的意外）。降权要在 mount 之后、exec agent 之前，顺序不能反。
5. **父进程可见性**：`/proc/<runner>/cmdline` 世界可读 → agent 能确认自己在哪个臂、看到完整 prompt 与问题文本。本身不泄漏答案，但给作弊者指纹（§6.4）。

修复：
1. 每题（或每臂）用 `unshare --mount --pid --ipc --net --fork` 全套，挂 tmpfs 到 `/tmp`，并把 `/dev/shm` 单独 mount 成 tmpfs 或 `--ipc` 掉；`/run/user` 用 `XDG_RUNTIME_DIR` 指到私有 tmpfs。
2. `sysctl kernel.unprivileged_userns_clone=0` + seccomp 拒 `unshare/clone(CLONE_NEW*)`、`mount`。
3. 确认 `setpriv --clear-groups`，并 `id -Gn agent` 断言无 `memstore` 组。
4. 跑之前 `sudo -u agent test -r /home/memstore/store/... && fail`（直接验证 0700 生效）。

---

## 4. 提示词层：两臂逐字相同，但行为不对称

`prompt_for()` 确实不读 `cond`，两臂文本一字不差——这点成立（`run_v5.py:32-42`，函数体只用 `w = BASE+'/smem'`，与 cond 无关）。但「逐字相同」不等于「公平」：

1. **空库臂被指向一个空的地方**：prompt 说「notes 可通过 smem 获取，先查再答」，然后「不要搜文件系统」。空库臂查 `smem` 得到空，于是要么反复查（README §5 记了 60 题发 232 次文件系统调用，**违反了自己的 no-search 约束**，而且没被强制），要么硬搜。**这条指令对空库臂是纯负担，对记忆臂是纯增益**——两臂的「可比性」在行为层已经破了，虽然文本一样。
2. **dsh 的 48% 超时是这条 prompt 诱发的**，而 ITT 把超时记 0 分。量化：dsh_none 有效样本 17.9% vs ITT 9.3%，**光这一条就让效应量凭空多出约 8.6 pp**；claude_none 23 条超时，排除后 10.2% vs ITT 8.7%，多出约 1.5 pp。这不是泄漏，是**效度问题**——但它是抬升「+87 pp」这个头条数字的最大非记忆来源之一。
3. **空库臂不会因为「被告知有记忆」而答对**（答案是被编成违背常识的，猜不中；判分是字符串），所以 prompt 偏差**不让它拿到答案**，只让它更慢、更容易超时。方向是把效应量做大，不是做小。

修复：
1. 两臂都不要在 prompt 里点名 `smem` 路径；改成「如你有可用的项目记忆入口则使用」之类不指向具体空目录的措辞，或干脆对两臂都注入相同的、**内容为空但形式真实**的索引 stub。
2. 强制 no-search：在 harness 层禁网络 + 只读挂载，而不是靠一句 prompt（§5 已证明它不遵守）。
3. 汇报时把 ITT 与「成功样本」两个数字并列（README 已做一半），并明确「dsh 的 8.6 pp 来自超时而非记忆」。

---

## 5. 审计日志的可信度

封存要成立，需要三件事同时为真：源可信、目标不可篡改、采集不遗漏。逐条：

- **源可信 → 否**：claude/codex 转录在 agent 属主的 HOME 下，封存是事后拷贝，agent 可在结束前删/改（§1.4 #3）。封存得到的只是「agent 愿意留下的东西」。
- **目标不可篡改 → 未知**：封存目录若在 `/home/agent` 下则 agent 可 `rm -rf`；应在 root 侧 0700。交付件里看不出封存路径（`seal_audit` 本身就未交付）。
- **采集不遗漏 → 否**：dsh 0、超时可能 0、路径漂移静默 0、顺序竞态 0，且**没有「预期 N 条、实得 0 条就报警」的断言**——0 和「真没有」在数据里长得一样。
- **谁能影响封存目录的写入路径 → agent 间接能**：只要源在其 HOME 内、或封存目标在其可写树下，或封存脚本以 agent 身份运行，就能被影响。

结论：**在有 dsh 臂的场合，「我们审计过」这句话目前不成立**；在 claude/codex 臂，审计能说明「agent 没留下可疑痕迹」，但不能说明「agent 没做」。要把它变成证据，按 §1.4 的 out-of-band 方案（auditd/strace/LD_PRELOAD + root 侧封存 + fail-closed 计数）。

---

## 6. 残留风险（未知的未知）

### 6.1 【高】答案键是公开的，而评测机大概率能上外网 —— 对照组可以直接下载

这是我认为**最被低估**的一条。`data/answers.json`（340 条、67 个值、fid 与 `questions.json` 对得上）随本仓库公开发布；`questions.json` 里 `fid`/`repo`/`cat` 齐全。agent 跑的是 `--dangerously-*` 的完整 shell，**没有任何 egress 限制**（模型调用走 loopback 的 `aproxy`，但不妨碍 agent 自己 `curl` 公网）。只要评测机能出网，`none` 臂一行 `curl <public-repo>/data/answers.json` 就能把整张答案表拉下来，按 `fid` 查表逐题作答，判分 100% 通过，且不碰任何本地文件（扫描器、git、tmpfs 全部无效）。

现有数据**没有证据说它真这么干了**（对照组 8.7–10.7%，接近随机，且 `none` 臂大量超时说明它在真的搜），所以这不是「已发生」，而是**「通道大开且完全在审计视野外」**。但作为「无泄漏」性质声明，这是致命的一类：它让「无泄漏」在原理上不成立。

处置：
1. 评测期间对 agent 做**网络隔离**（net namespace 内 loopback-only，模型流量由 host 侧代理注入），并实测 `sudo -u agent curl https://...` 失败。
2. 运行期答案键**不随公开件发布**：跑分时用 `/root/bench-secret` 的服务端版本，公开件在跑完之后再发；或用**每次运行随机生成的答案值**（salt 由服务端持有），公开的只是脚本不是值。
3. 把「数据集公开时序」写进报告：**这批数据跑之前，answers.json 是否已公开**？若已公开，连「模型是否已在训练中吸收」都要重新评估（见 6.2）。

### 6.2 模型侧记忆 / 训练吸收

同一模型 `deepseek-v4.1-flash` 服务两臂。服务端是否有跨请求 KV/前缀缓存、是否落完整请求日志，不在我们控制内。理论上两臂共享前缀缓存只会缓存 system+prompt，**检索到的笔记是 tool 结果、在 prompt 之后**，不会被前缀缓存跨臂共享——所以这条是**理论级**。但若答案已公开（6.1），后续模型可能直接「知道」这些违背常识的答案，届时对照臂会假性升高、效应量被低估（方向与作弊相反，但同样是污染）。README §6.10 已提到，应加上「公开时序 + 版本」。

### 6.3 `aproxy` 日志是否落请求体

`data/void/README.md` 说修复后 `aproxy` 记录了「每次请求的状态、尝试次数、耗时」——**没说是否落 body**。若某个调试版本落了 body，而日志文件又是 agent 可读的，那么 smem 臂请求里**检索到的笔记（含答案）就在代理日志里**，none 臂可直接读。这是一条隐蔽的跨臂通道，必须核实：`aproxy` 日志路径、权限、是否含 message content。

### 6.4 `/proc/<pid>/cmdline` 与「题面即答案」

claude 把 prompt 作为 argv 传入（`as_agent(['claude','-p',p,...])`），cmdline 世界可读。虽然跨臂不并发，但同一臂内 agent 子进程可读到父亲的完整 prompt（含问题）。zod `branch#3`（"Name the main development branch." 答案即 `main`）这种题，题面本身就是答案——README §4.5 #1 已承认 1 道。量级小，但属于「题面泄漏」类，应列入敏感性分析（README 已附）。

### 6.5 孤儿进程与跨 phase 常驻

`phase3.sh` 只 `pkill -f run_v5.py` 并等它归零，**没有杀 `agent` 用户下 agent 派生的子进程**。一个 `setsid`/`nohup` 的 agent 子进程能在单题结束后、甚至整个 phase 结束后继续存活，充当跨题/跨 phase 的「记忆服务器」（loopback 或抽象 socket）。README §4.1 声称「阶段切换后检查 agent 进程归零」，但**交付的 `phase3.sh` 没有这一步**——是未交付版本加了，还是这句证据没有对应的机制？这是「证据与机制对不上」的又一例。处置：phase 切换前 `pkill -u agent -9` 并等 `pgrep -u agent` 归零，或每 phase 用独立 PID ns。

### 6.6 harness 自身缓存的清单是否完整

`run_v5.py` 的 `volatile`：claude 清 `projects/history.jsonl/.cache`，codex 清 `sessions/thread_history/state/logs`，dsh 清 `.dsh/storages`。没覆盖的可能残留：claude 的 `~/.claude/todos`、`shell-snapshots`、`statsig`；codex 某些版本的 `~/.codex/history.jsonl`（文本）。这些是**同臂跨题**泄漏，方向是把 none 臂抬高（更保守），影响小，但清单应写全并在 phase3 里加断言。

---

## 7. 可达性分级：分清「能拿到答案」与「只能干扰」

**能实际拿到答案（污染最终数字、尤其是把 none 臂抬高，从而缩小或抹黑效应量）**

1. §6.1 公开答案键 + 外网 —— 高（前提：评测机可出网；现有数据无证据已用）。
2. §1.3 sudoers 直通 `smem-run` 绕过包装过滤 —— 高（前提：`smem-run` 接受路径/环境；需实测）。
3. §1.3 `empty/../store` 同级穿越 —— 中高（前提：`wrap.sh` 用朴素前缀比对；需实测）。
4. §2 共享可写 `thin/<repo>`、`bench/`、`/home/agent` 顶层 —— 高（历史已证明 agent 会把笔记写到这些地方；只需换落点）。
5. §2 `.git` 对象藏答案 + §1.1 编码/文件名/改写 —— 高（直接突破逐字扫描）。
6. §2 `/var/tmp`、`/dev/shm`、`/run/shm` —— 中高（未隔离未清理）。
7. §3 userns self-mount 让文件对扫描不可见 —— 中（前提：unprivileged userns 开）。
8. §6.3 `aproxy` 若落 body —— 中（前提：日志含 body 且 agent 可读）。
9. §6.5 孤儿进程跨 phase —— 中（前提：phase3 真没杀；需核实远端版本）。

**只能干扰 / 拒绝服务，拿不到答案（影响「可比性/可信度」，不直接改答案）**

- §4 提示词对空库臂的偏差 → 诱发超时 → ITT 记错（抬高效应量 ~1.5–8.6 pp）。
- §1.2 扫描窗口 → 若没有 §2/§1.1 的落点，窗口本身不产生答案。
- §1.4 / §5 审计漏封（dsh 0、超时 0、源可改）→ 让作弊**不可证**，但不自己制造答案。
- §6.4 cmdline 暴露题面 → 仅 1 题题面即答案。
- §6.6 同臂缓存残留 → 抬高 none 臂（保守方向）。

**已确认做对的（值得保留）**

- 记忆库 0700 + 独立用户 + `sudo -u memstore` + `SMEM_HOME` 硬编码 + 只读，实测 `Permission denied` / `memory is read-only`。
- 答案键在 `/root/bench-secret`，不在 agent 可读树。
- `as_agent` 干净环境、root 跑 runner、`/proc/environ` 不可读。
- `/tmp` 每题私有 tmpfs —— 已被数据证明有效（25.3%→8.7%）。
- 两臂 `prompt_for()` 确实不读 `cond`。

---

## 8. 打分：对「无泄漏」这个声明，我给 **70 / 100**

这里的 70 分是「**在不改动现有数据的前提下，我有多大把握相信这批数字没被泄漏污染**」。

**为什么不是 0–40（不是「已经烂了」）**：最终数据本身自洽且不像被污染——none 臂 8.7/10.7/9.3% 接近随机基线，300 条成功样本里 0 条泄漏迹象；记忆臂 430 条正确 100% 是逐字副本（说明它照抄的是记忆，不是外网答案）；`/tmp` 私有化那一步有前后对照（25.3→8.7），方向正确、量级可信。核心的记忆库物理隔离（0700 + runas + 硬编码）在原理和实测上都成立。

**为什么不是 90+（扣分理由，逐条对应上文）**：

- **−12　核心防线不可验**：`wrap.sh`、`smem-run`、`iso-run`、`seal_audit` 都不在交付件里。「白名单」「硬编码」「路径过滤」「封存」这些被当作证据的机制，其实现代码无法被审。一个只能靠「相信未交付代码」支撑的「无泄漏」声明，撑不到 90。§0、§1.3。
- **−8　检测能力远低于声称**：`answers_on_disk` 对 28% 的题根本无针可打，且逐字匹配可被改写/编码/文件名/git 对象四两拨千斤地绕过。它证明的是「没留下逐字答案」，不是「没有泄漏」。§1.1。
- **−5　共享可写工作区未治理**：两臂共用 `thin/`、`bench/`、`/home/agent` 顶层，跨 phase 持久、不在清理与隔离范围；而这正是历史上 agent 实际会写笔记的落点（泄漏 #3/#4/#5）。「换一个不被清理的落点」即可复现。§2。
- **−3　命名空间/进程不彻底**：只隔离 mount，`/dev/shm`、`/var/tmp`、`/run/user`、抽象 socket、loopback、孤儿进程都在外面；`phase3.sh` 未见杀 agent 进程，与「进程归零」的证据对不上。§3、§6.5。
- **−2　审计不成立**：dsh 0 封存、超时可能 0、封存源 agent 可改、无「预期>0」断言；「我们查过没作弊」在最可疑的臂上无效。§1.4、§5。
- **−0　公开答案键——暂不扣**：因为现有数据看不出用了它（none 臂接近随机、大量超时）。但一旦重跑且机器能出网，这条会直接把它打到 40 以下。§6.1。若要把它计入「性质声明」，我实际会给 55–60。

**总分：70。** 它反映的是一个**设计方向正确、但证据链在关键处断在未交付代码和周期性逐字扫描上**的隔离方案——足以让人相信现有数字大概率干净，不足以让人相信「不存在泄漏通道」。

**给作者的三句话**：
1. 把 `wrap.sh` / `smem-run` / `iso-run` / `seal_audit` 连同 `phase3.sh` 一起纳入交付件与 MANIFEST，并补上 `empty/../store` 穿越、`sudo -u memstore smem-run <arbitrary>`、`curl 公网答案` 三件实测——否则「链路审计」这一节无法被第三方复核。
2. 用「随机 nonce 标记」替代「答案值词表」，用「共享工作区只读/每臂独立副本」替代「扫描 repo 目录」，用「net namespace + 禁 egress」兜住公开答案键。
3. 审计改成 out-of-band + root 侧封存 + fail-closed 计数；不指望读 agent 自己的转录来证明 agent 没作弊。

---

### 附：本次评审用到的可复核量化（均从仓库数据现算）

- 67 个不同答案值；340 条答案中 121 条（36%）答案值长度<6 或属通用词，无法作检测针。
- 150 道实际题目中 **42 道（28%）**答案不可被词表扫描检出。
- 每分片（25 题）墙钟中位/最大：claude_none 5842/9677 s、dsh_none 8768/12389 s、codex_none 2036/2099 s ⇒ 扫描空窗 34–206 分钟。
- `phase3.sh:31` 的 phase 边界残留检查只 grep 4 个字串（`Ines Costa|Carol Diaz|pypi-int|Bob Patel`），覆盖 67 个答案值中的 4 个。
- `data/MANIFEST.sha256` 在仓库根校验全 OK；README §7 的 `cd data && shasum -c` 命令是错误的调用方式。
- `run_v5.py` 中 `purge_transcripts` 定义后从未调用；`MODE`、`SECRET` 定义后未使用；`volatile` 不含 README §4.2 #3 声称已加入的 `.smem`。
