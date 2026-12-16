# 容器化复现

这套评测原本跑在一台共享主机上，为了不让"记忆臂"读到自己不该读的东西，需要
一堆宿主机级操作：独立 uid、sudoers、mount namespace、nftables 出口白名单。
这些东西既能隔离，也能闯祸——调试时把内层脚本单独拿出来以 root 跑过一次，
四层 tmpfs 挂载直接落在宿主机上，把 `/run` 盖掉，sshd 和 docker 一起失联了
17 小时。

容器把这件事变简单了：一个用户、一个文件系统、一个网络命名空间。"记忆臂不能
读存储"不再靠权限链保证，而是靠**不挂载**它。

## 快速开始

```bash
# 1. 构建（约 200 MB，不含仓库快照）
docker build -f docker/Dockerfile -t smem-eval:1.0 .

# 2. 跑一个臂
./docker/run_arm.sh claude smem          # 前 5 题
./docker/run_arm.sh claude none --all    # 全部 150 题
```

需要准备的东西（都在 `run_arm.sh` 顶部可覆盖）：

| 变量 | 含义 | 默认 |
|---|---|---|
| `REPOS` | 干净的仓库树（不含 `AGENTS.md`） | `./repos` |
| `REPOS_AGENTS` | 同上，但每仓库多出生成的 `AGENTS.md`/`CLAUDE.md` | `./repos_agents` |
| `GLOBALS` / `GLOBALS_AGENTS` | 全局笔记目录（后者含指令文件） | `./globals*` |
| `MEM` | `smem` 静态二进制 | `./bin/mem` |
| `STORE` | 记忆库（只有 `smem` 条件会挂） | `./store` |
| `MODEL_BASE` | 模型端点 | `http://host.docker.internal:18081` |

## 三个条件怎么隔离

| 条件 | 挂载 | 结果 |
|---|---|---|
| `smem` | `/store` + `/eval/bin/mem` | 能读记忆 |
| `none` | 只有 `/eval/bin/mem`，**不挂 store** | 读不到 |
| `agents` | `/eval/repos_agents`，**不挂 store** | 记忆来自 `AGENTS.md` |

`run_container.py` 在开跑前会检查这个前提，不满足就拒绝启动：

```
cond=none but the store is mounted; refusing to run
```

判断依据是 store 根目录下的 `config.json`，不是"目录存在"——镜像里本来就有一个
空的 `/store`，用目录存不存会误判。

## 全量重跑

```bash
./docker/chain_blocks.sh            # 10 个块 × 9 个臂
./docker/chain_blocks.sh 00 01      # 只跑指定块
```

每个块的九个臂并发执行，占用同一时间窗口——这正是分块的目的：上游延迟漂移不会
集中砸到某一个臂上。

超时按 harness 固定为已发布数据的值（claude 420s / codex 540s / dsh 360s）。已发布
数据里对照组中位耗时 142 秒、150 题里 54 题超时，所以收紧超时会人为制造对照组
失败，两批数据也就不可比了。

## 已验证

```
claude  smem    5/5      含全局题
claude  agents  5/5
claude  none    见下
```

`none` 臂答不出需要记忆的题（`genfiles#2` 空答案、`approver#3` 答成
"It looks like your message got cut off"），这正是对照组该有的样子。

## 和宿主机版的关系

- **已发布的 1350 次结果来自宿主机版**（v1/v2 隔离），不是这套容器。
- 容器版是给下一次重跑准备的，也是给想复核的人准备的。
- 容器版**没有复刻** v3 的出口白名单。需要的话在 `docker run` 上加
  `--network` 限制，或把 `MODEL_BASE` 指向一个只转发到模型端点的代理。

## 踩过的坑（都真实发生过）

| 现象 | 原因 | 处置 |
|---|---|---|
| codex 直接答对对照组题目 | 镜像里带着 `answers.json`，它执行 `json.load(open(...))` 读了出来 | 镜像不再包含答案键与语料；开跑前扫描，命中即中止 |
| 泄漏扫描误报自身 | 扫描器把 needle 常量写在自己源码里 | 排除扫描器文件 |
| 上一轮结果被下一臂读到 | 结果目录跨臂共享 | 每臂独立目录，且开跑前清空 |
| dsh 报 `no API key for provider deepseek-official` | 用了 headless 自己的 patch，没叠加 dsh-tui 的 | profile 取 headless，patch 取 dsh-tui |
| dsh 报 `EROFS` | profile 目录只读挂载，它要写 `cordis.yml` | 启动时复制到容器内 HOME |
| `Permission denied /eval/run_container.py` | 绑定挂载的文件属主是宿主用户 | 执行器改用镜像内副本 |
| 全局题找不到目录 | 把 `__global__` 当成仓库名拼进路径 | 全局题直接用 globals 目录本身 |
| 对照组 `mem` 报错而非返回空 | `none` 臂完全不挂库 | 改为挂空库，与已发布用法一致 |
| 仓库目录缺失时静默退回树根 | 原逻辑 `cwd = base if isdir(base) else tree` | 改为硬失败，避免"看起来像低分" |
| 泄漏扫描误报合法输入 | `globals*` 含笔记正文 | 白名单排除 `repos*`/`globals*`/`code` |

## 开跑前的自检（每次重跑都要走一遍）

```bash
# 1. 正检：记忆臂必须能读到笔记
# 2. 负检：对照组必须读不到
# 3. 金丝雀：三个 harness 在 agents 臂上各答对一题（含一道全局题）
```

执行器在每次启动时自动做前两项，不满足直接中止：

```
ABORT: cond=smem but `/store` holds no notes (0 .md files)
ABORT: cond=none but /store holds 340 notes; refusing to run
ABORT: cond=agents but <dir> has no instruction file
```

金丝雀需要手工跑，因为它要真实调用模型（见 `docker/canary.ids`）。

### 预检断言

开跑前 `run_container.py` 会验证当前条件下的记忆可达性，任一不满足即 `ABORT`（不静默降级）：

| 条件 | 断言 |
|---|---|
| `smem` | 库内笔记数 >= 1，且 `mem search <demo>` 命中非空 |
| `none` | 库内笔记数为 0（只允许 `MEMORY.md`），且搜索返回空 |
| `agents` | 题目涉及的每个仓库都有 `AGENTS.md` 或 `CLAUDE.md` |

`agents` 的检查只覆盖**题目实际问到的**仓库。语料按设计只覆盖部分仓库时（例如真实文档实验只有 7 个仓库有文档），
要求磁盘上每个目录都有指令文件会让实验跑不起来，而这条断言本来要防的是"题目问到的仓库没有指令文件"。

## 已知限制

- `codex` 是 307 MB 的静态二进制，不在公网 registry 上，构建时需放到
  `docker/ctx/codex`，伴随的 `docker/ctx/codex-code-mode-host` 一起放。两个文件都
  不随包分发；缺了也能构建成功（`docker/ctx/` 里只有一个说明文件），只是镜像里没有
  codex 臂。
- `dsh` 从 npm 装（`--build-arg DSH_VERSION=...`），默认跳过。
- 仓库快照不打进镜像（845 MB × 2）。需要完全相同的历史树，请用本包
  `repos.json` 里的提交号自行拉取，或用 `code/gen_agents_md.py` 重新生成
  `AGENTS.md`。
- 三个 harness 的版本在 Dockerfile 里钉住；改版本就不再是同一场实验。
