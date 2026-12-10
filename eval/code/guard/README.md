# 隔离防护脚本

这些脚本是评测机上 root 安装的防护组件，原样收录以便审计。

评审指出过一个问题：如果只交付 `run_v5.py` 而把防护逻辑留在机器上，读者无法核对「无泄漏」这个声明。所以这里全部公开。

| 文件 | 安装位置 | 作用 | 状态 |
|---|---|---|---|
| `iso-run.txt` | `/usr/local/bin/iso-run` | v1：私有 `/tmp` + `/var/tmp` | 产生当前数据 |
| `iso-run.v2.sh` | 任意 | v2：增加 `/dev/shm`、`/run` 隔离，并在销毁前复制私有 `/tmp` 到审计目录 | **第二轮使用**（`/run` 隔离为评审后补加，第二轮实际用的是不含 `/run` 的版本，见 README §7） |
| `wrap.sh.txt` | 模板 | 记忆访问包装脚本模板，`__STORE__` 为 store 占位符 | 当前 |
| `smem-run.txt` | `/usr/local/bin/smem-run` | 由模板实例化，含只读白名单与路径穿越过滤 | 当前 |
| `repo_guard.sh` | 任意 | 把仓库快照置只读，并用清单校验跨臂未被改动 | **第二轮已使用**：10 块全部 `clean` |
| `leakscan.py` | 任意 | 泄漏扫描 v2：答案值 + 笔记文件名 + 索引行三要素 | **第二轮已使用**（`run_v5.py` 内的 `answers_on_disk`） |
| `iso-run.v3.sh` | root | v3：按臂名解析 uid（`arms.map`），独立 uid + 独立 HOME | **未用于任何已发布数据，且当前未通过端到端验证**（见下方状态） |
| `arms.map` | 任意 | 臂名 → uid/gid/home 的映射表 | 安装到 `/etc/smem/arms.map`，root 持有 |
| `setup-arms.sh` | root | 建 6 个臂账号（61001–61006）+ 安装 nftables 出口白名单 | 一次性执行，已在评测机跑通 |
| `setup-users.sh` | root | 预置 6 个臂账号（uid 1001–1006）与 sudoers | 配套 v3，需先在评测机执行一次 |
| `setup-net.sh` | root | 为 6 个臂 uid 安装持久出口规则 | 配套 v3，需先在评测机执行一次 |

## 为什么有 v1 / v2

当前 900 条数据由 v1 产生。v2 修了 v1 的三个问题，但**没有用 v2 重跑**——所以 v2 是给下一轮准备的，不是当前数据的来源。

| v1 的问题 | v2 的改法 | 对当前数据的影响 |
|---|---|---|
| 只隔离 `/tmp`、`/var/tmp`，`/dev/shm` 与 `/run` 仍共享 | 一并挂 tmpfs | 审计已检查这些路径无残留；理论风险未实测 |
| 销毁 tmpfs 导致 dsh 工具调用不可审计 | 销毁前复制到审计目录 | 当前 dsh 臂确实无审计痕迹 |
| **v1** 扫描规则只覆盖 28/56 个答案值与 103/150 题 | **v2 已修**：增加笔记文件名与索引行两类检测针，并以 root 扫描、不可读即中止 | 事后对未覆盖值补扫，命中 0 |

## 关键约束

- `agent` **没有** `iso-run` 与 `smem-run` 的直接执行权，只经 sudoers 白名单：
  `agent ALL=(memstore) NOPASSWD: /usr/local/bin/smem-run`
- 记忆库 `/home/memstore` 权限 `0700 memstore:memstore`，agent 无法遍历
- 包装脚本内 `SMEM_HOME` 硬编码；实测 `SMEM_HOME=/home/memstore/store` 覆盖无效
- 只读白名单仅含 `index` `read` `search` `status` `check` `list` `ls`；`read`/`search` 的参数拒绝 `..` 与 `/`

## 移植清单

`smem-run`、`wrap.sh`、`iso-run`、`run_v5.py` 里的路径都是评测机特有的。移植时改这些：

| 位置 | 改什么 |
|---|---|
| `run_v5.py` | `SMEM_EVAL_BASE` / `SMEM_EVAL_STORE` / `SMEM_EVAL_EMPTY` / `SMEM_EVAL_AUDIT` / `SMEM_EVAL_SECRET` / `SMEM_EVAL_ISO` 环境变量 |
| `smem-run` | `/home/memstore`、`/home/memstore/smem-bin`、`SMEM_HOME` |
| `iso-run` | `--reuid=1001 --regid=1001` 改成你的非特权用户 UID/GID |
| `repo_guard.sh` | `SMEM_EVAL_BASE` |

`iso-run` 需要 root 创建 mount namespace（非特权用户无法 `unshare --mount`），因此必须由 root 安装并被 sudoers 允许。

## 已知不足

- `iso-run` 不隔离网络。若 `answers.json` 公开且 agent 能出网，理论上可回传答案——本轮评测机的 agent 无外网出口
- `repo_guard.sh` 只能证明「没有变化」，不能阻止 agent 在只读挂载下尝试写入并失败（这本身是可观测信号，应纳入审计）

## v3 状态（2026-12-02：端到端验证通过）

**仍未用于任何已发布数据**——1350 次正式结果由 v1/v2 产出。v3 是为下一轮准备的
隔离层，现在可以用了。

| 检验 | 结果 |
|---|---|
| uid 冲突（曾把对照组落到 `memstore`） | 每臂独立 uid 61001–61009，安装期断言 uid 空闲。实测 `uid=61002` |
| 读记忆库 `/home/memstore` | `Permission denied` |
| 读其它臂 HOME | `Permission denied` |
| 臂越权成另一臂 | `argv says 'claude_smem' but caller is 'claude_none'` |
| 代理 127.0.0.1:18081 | `PROXY_OK` |
| 网关 192.0.2.10:3000 | `GW_OK` |
| 外网 1.1.1.1:443 | `NET_BLOCKED` |
| 本机 22 端口 | `SSH_BLOCKED` |
| 模型密钥 | 只送到 dsh 臂；claude/codex 臂为空；不进 argv |
| `SMEM_EVAL_ISO` 指向 v3 但未开 `SMEM_ARM_UIDS=1` | 启动即中止（不再静默降级） |
| 三个 harness 端到端出题 | claude / codex / dsh 均 `rc=0` 且答案正确 |

### 修掉的三处缺陷（都曾让结果失真）

1. **uid 用 1001+偏移**：该机上 1001 是 `agent`、1002 是 `memstore`，对照组会以
   记忆库属主身份运行。改为 `/etc/smem/arms.map` 显式映射 + 安装期断言。
2. **臂名取自 argv**：任何臂都能冒充另一个臂。改为从调用者身份判定，argv 只做
   交叉校验。
3. **沙箱内命令根本不执行**（rc=0、无输出）：内层 `sh -c "..."` 字符串里注释
   中含反引号，被 shell 当成命令替换执行了。改为写 runner 文件再执行，命令串
   完全不经过 shell 解析。

### 前置条件

`setup-arms.sh` 会从 `/home/agent/cells/<arm>` 复制 harness 凭据（`settings.json`、
`apiKeyHelper` 等）到臂自己的 HOME，并重写 `apiKeyHelper` 路径——否则 harness
启动后未认证，每题都答 `Not logged in`。
