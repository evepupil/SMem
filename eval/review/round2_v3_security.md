# v3 隔离层对抗式评审（round 2）

- 评审对象：`code/guard/iso-run.v3.sh`（144 行）、`code/guard/setup-arms.sh`（102 行）、`code/guard/arms.map`、`code/run_v5.py`（443 行）、`README.md` §4/§5/§7/§8、`code/guard/README.md`
- 评审方式：逐行静态阅读 + 与 v1/v2 实现对比 + 与作者提供的"已验证（2026-12-01 实测）"清单逐项对账
- 评审日期：2026-12-01
- 需要说明的边界：本次评审**没有**评测机访问权（工作目录只有包内文件，`nft`/`setpriv`/`unshare` 均不在本机）。因此凡涉及内核/工具行为的判断，我区分了「代码可直接读出」与「需在评测机上一条命令验证」两类；后者都在文末给了可直接粘贴的复核命令。

---

## 0. 结论

**Request changes（不 merge）。**

v3 的**设计方向是对的**，而且有几处做得比 v1/v2 明显好（见 §11 的"应当保留"）。但按当前代码，v3 **一个 harness 也跑不起来**，而作者提供的实测证据全部落在 `id` / `cat` / `nc` 这类探针上，从未经过真实执行路径。所以"v3 已实测"是真的，"v3 可用"是假的——这两件事被同一句话表达了。

四条 merge blocker：

| # | 问题 | 位置 | 后果 |
|---|---|---|---|
| **B-1** | 新 uid 的 HOME 不可用：`HOME_DIR` 解析后从未使用（`iso-run.v3.sh:52` 是死代码），且 `/home/arms` 是 `0700 root:root`（`setup-arms.sh:31`），连它自己的 arm 都进不去 | `iso-run.v3.sh:52,106,122`；`setup-arms.sh:31,51` | 六个臂的 harness 全部无法启动/无法写状态 → 空答案，且被当作"答错"计分 |
| **B-2** | 给每个臂写了 `(root) NOPASSWD: /usr/local/bin/iso-run-v3` 且不限参数 | `setup-arms.sh:61` | 任一臂可 `sudo -n iso-run-v3 <别的臂> -- /bin/sh`，以**别的臂的 uid** 执行命令——v3 的 uid 隔离被自己的 sudoers 抵消（当前被 B-1 的 bug 意外掩盖） |
| **B-3** | 默认 `SMEM_ARM_UIDS=0`，默认 ISO 是 v1（`--reuid=1001`），README §8 的复现指令也只给 v1/v2 路径 | `run_v5.py:36-38`；`README.md:452` | 默认=共享 uid 1001，即 B1 原缺陷原样保留；而 §5/§7 的表述会被读成"包已隔离"。**fail-open** |
| **B-4** | `PASS_FILE` 建在宿主 `/run`，随后 namespace 内 `mount tmpfs /run` 把它遮掉 | `iso-run.v3.sh:88` vs `:116` | API key 注入机制**完全失效**；且真正的泄漏在别处（key 在 `sudo` 的 argv 里，见 §5） |

> B-1 与 B-2 是一对：现在 `/home/arms` 是 0700 root，所以 B-2 借来的 uid 也读不到东西——**修好 B-1 的那一刻，B-2 立刻变成可利用**。两个 bug 互相掩盖，这是最容易在"实测通过"里漏掉的情形（作者的负向测试正好无法区分二者，见 §10）。

严重度汇总：

| 问题 | 判断 | 严重度 | 是否 blocker |
|---|---|---|---|
| Q1 uid 断言挡住 memstore | **部分成立**（进程层挡住，工程层没挡住） | 中 | 否 |
| Q2 nft 绕过 | **成立**（不是规则顺序问题，是"按 uid 拒绝"模型本身） | 高 | 是（需改模型或补披露） |
| Q3 运行期不碰 nft / 并发 | **成立**（少有地干净），但有 3 处竞态 | 中 | 否 |
| Q4 HOME | **成立，且是致命的** | 严重 | **是** |
| Q5 环境变量 / PASS_FILE | **成立**（机制失效 + argv 泄漏 + 日志脱敏不全） | 高 | 是 |
| Q6 CAPTURE | **成立**（无大小上限；注释所言"size-capped"不存在） | 中 | 否 |
| Q7 fail-closed | **部分成立**（脚本层 fail-closed，管线层 fail-open） | 高 | 是 |
| Q8 sudoers | **(memstore) 保留是对的**；但新增的 (root) 规则是致命的 | 严重 | **是** |
| Q9 默认值 | **成立**（fail-open，且文档未提开关） | 高 | 是 |
| Q10 验证≠运行 | **成立**（8 处差异，根因是缺正控制） | 高 | 是 |

---

## 1. Q1 — B1 原缺陷：断言能不能挡住 memstore？

### 1.1 挡得住的部分（应当记账）

三层独立检查，且都是"按性质拒绝"而不是"按名字拒绝"：

1. `setup-arms.sh:39-43` 安装期 uid 占用检查：
   ```sh
   owner=$(getent passwd "$uid" | cut -d: -f1 || true)
   if [ -n "$owner" ] && [ "$owner" != "$arm" ]; then ... exit 78
   ```
   uid 1002 会被 `getent` 解析成 `memstore`，与 `claude_none` 不等 → 拒绝。这条确实拦住了 1001+offset 的历史写法。
2. `iso-run.v3.sh:56-59` 运行期账号↔uid 交叉验证：`id -u "$ARM"` 必须等于 map 里的 uid。即使有人改了 map，也没法让自己变成别的 uid（改 map 里的 uid 会导致 `id -u` 不匹配而 abort）。这一点设计得好，值得保留。
3. `iso-run.v3.sh:60-64` 保留 uid 拒绝：`''|0|1001|1002`。

另外 `setup-arms.sh:40` 的 `owner != arm` 比较同时挡住了"两个臂共用一个 uid"的写法（第二个臂会看到 `owner=第一个臂名`）。√

### 1.2 挡不住的部分

**F1-1（中）保留名单是枚举，不是性质。** `iso-run.v3.sh:60-64` 只拒绝 4 个字面量。任何"有特权但不在名单里"的 uid 都能通过：最现实的是 **uid 1000**（Ubuntu/云镜像默认用户，通常带 `NOPASSWD: ALL`）、501、65534。arms.map 是 root 持有，所以这不是提权面，而是**防呆面**：一处 typo 把 `61002` 写成 `1000`，安装期检查 `getent passwd 1000` → 若该账号恰好不叫这个臂名就会 abort，但如果臂名被改成 `ubuntu`（例如为了"复用现成账号"），全线通过，对照组直接拿到一个 sudo 账号。
- 攻击场景：不是外部攻击，是**误配置直达最坏结果**，而 v3 的卖点正是"断言挡住误配置"。
- 修复：把保留判断换成性质断言——
  ```sh
  # 必须是专用臂账号：uid 落在专用带内、home 在 /home/arms/ 下、不在任何特权组
  case "$EXPECT_UID" in 610[0-9][0-9]) ;; *) echo "uid out of band" >&2; exit 78;; esac
  case "$HOME_DIR" in /home/arms/*) ;; *) echo "home not under /home/arms" >&2; exit 78;; esac
  for g in sudo wheel adm docker root; do
    id -nG "$ARM" | tr ' ' '\n' | grep -qx "$g" && { echo "arm in privileged group $g" >&2; exit 78; }
  done
  ```

**F1-2（中）安装期不校验"已存在账号"的 uid。** `setup-arms.sh:45-48` 只在账号**不存在**时 `useradd`；若 `claude_none` 已存在但 uid 是 5000，安装脚本**跳过创建**，仍然按 map 的 61002 去 `install -d -o 61002` 建 home、写 sudoers，最后打印 "arms provisioned" 成功。真实失败要等到运行时 `iso-run.v3.sh:56` 才出现 → 而且被 §7 的管线吞掉。
- 修复：`if id -u "$arm" >/dev/null 2>&1 && [ "$(id -u "$arm")" != "$uid" ]; then echo "... existing account uid mismatch"; exit 78; fi`。

**F1-3（高，= B-2）任何臂都能借到别的臂的 uid。** 见 §8。这条让"uid 隔离"在最需要它的地方（跨臂读 HOME）失效。

**F1-4（中）断言失败被计为"答错"，不是"中止"。** 见 §7。

### 1.3 判断

**部分成立。** "uid 不会落到 memstore/agent"这一具体缺陷已修复且有冗余；但断言是"枚举黑名单 + 单点账号比对"，没有"臂账号必须是专用、低权、home 在指定树下"的性质保证，且安装期与运行期的校验不对称（安装期会假成功）。

---

## 2. Q2 — nftables：顺序没问题，模型有问题

先回答被问到的三点，再回答没被问到但更重要的。

### 2.1 规则顺序

`setup-arms.sh:83-91`：

```
table inet smem_arms {
  chain out {
    type filter hook output priority filter; policy accept;
    meta skuid $UIDS ip  daddr 127.0.0.1  tcp dport 18081 accept
    meta skuid $UIDS ip  daddr 192.0.2.10 tcp dport 3000 accept
    meta skuid $UIDS ip6 daddr ::1        tcp dport 18081 accept
    meta skuid $UIDS counter reject
  }
}
```

顺序**正确**：两条 accept 在前，catch-all reject 在后，nft 是首匹配。没有"reject 提前生效把代理也干掉"的问题，也没有"accept 写在 reject 之后"的低级错误。

### 2.2 ICMP：不是绕过点

catch-all 规则不带协议限定，所以 ICMP 从臂 uid 发出会被 `reject` 掉（包括 ICMP 隧道/`ping` 隧道）。比需要的更严，但方向正确。
副作用（非安全）：去网关的 ICMP 也被拒，PMTU 发现可能退化；大响应经代理时若被分片会有长尾。可以给网关补一条 `icmp type { destination-unreachable, time-exceeded, packet-too-big } accept`。
**版本相关点**：`inet` family 下的裸 `reject` 默认 reject 类型随 nft 版本变化（`icmp` vs `icmpx`）。老版本在 v6 包上可能加载失败或选错类型。加载失败会被 `setup-arms.sh:94-98` 捕获并 abort（fail-closed，好），但错误信息是 `nftables rejected the rule set`，不指向具体规则。建议显式写 `reject with icmpx admin-prohibited`，并在安装后对 **IPv6 单独**做一次探测（作者实测只测了 `1.1.1.1:443`，纯 v4）。

### 2.3 IPv6：不是绕过点，但有一条没人管的缝

只有 `::1:18081` 被放行，其余 v6 落到 catch-all。逻辑上闭合。
缝在**安装**：如果评测机开着 v6，而 `setup-arms.sh:88` 这条在某个 nft 版本上加载失败，整个 `nft -f` 会回滚（fail-closed）；但如果有人手工删掉这条，`iso-run.v3.sh:68` 的检查仍然通过（它只 grep uid）。见 2.5。

### 2.4 "空 skuid"：这不是绕过，这是设计

`meta skuid $UIDS ... reject` 只匹配这 6 个 uid；**policy 是 accept，所以"不是这 6 个 uid"等于放行**。

```
                 ┌─ skuid ∈ {61001..61006} ─→ 只放 代理:18081 / 网关:3000，其余 reject
packet (output) ─┤
                 └─ skuid ∉ {61001..61006} ─→ policy accept（全放）
```

也就是说，这**不是出口白名单，是"6 个 uid 的黑名单"**——名字叫 allowlist，语义是 denylist。任何"不是臂身份"的包都畅通：`skuid=0`（kernel/root 生成）、`skuid=1001`（agent）、`skuid=1002`（memstore）、以及 **skuid 未设置的包**（某些内核生成的 ICMP 差错、以及从别的进程 SCM_RIGHTS 传过来的已连接 socket）。

这不是理论问题，臂有**三条现成的、被 sudoers 正式授权的非臂身份通道**：

| 通道 | 位置 | skuid | 能否出网 |
|---|---|---|---|
| `sudo -n smem-run-<arm> …` | `setup-arms.sh:62` | 1002 memstore | **不受限**（且包装脚本 `exec` 的是 `/home/memstore/smem-bin`，见 `code/guard/smem-run.txt:14`） |
| `sudo -n iso-run-v3 …` | `setup-arms.sh:61` | 0 root（setpriv 之前以及 `nft` 调用本身） | 不受限 |
| `127.0.0.1:18081` 代理 | `setup-arms.sh:86` | 代理进程的 uid（root 或 1001） | **完全不受限**，由代理自己决定去哪 |

- 攻击场景 A（最现实）：臂 → `127.0.0.1:18081` → `aproxy`。`aproxy.py` **不在包内**（`find . -name '*aproxy*'` 无结果，只在 `run_v5.py:275,293` 与 `phase_sub.sh` 里作为文件名出现）。它是"Claude / DSH 共用的协议转换代理"（`README.md:401`、`data/void/README.md:7`）。作者实测 `PROXY_OK` 证明臂**能连上它**；但它是否会把请求转发到任意 host，包内无法核对。如果它是"HTTP 代理"而不是"固定上游的协议转换器"，白名单就是装饰。
- 攻击场景 B：臂 → `sudo -n smem-run-<arm> …` → 以 memstore 身份；`skuid=1002` 不在集合里 → `policy accept`，出网零限制。包装脚本本身有子命令白名单（`smem-run.txt:2-9`），当前看是只读的，所以这条链要成立需要 `smem-bin` 自身有网络访问/URL 参数——**但这是"靠下游组件碰巧不联网"，不是隔离**。
- 攻击场景 C：任何未来的 setuid 程序（`ping`、`mount`、发行版自带 helper）打出的包 `skuid=0`，直接绕过。

- 修复（按代价排序）：
  1. **最便宜**：把"被授权的非臂身份"也纳入拒绝集，并对 root/memstore 的**目的地址**做限定。arms.map 里 `skuid { 61001-61006, 1002 }` + 单独为 root 保留"只准去代理/网关"：
     ```
     meta skuid { 1002 } counter reject
     meta skuid 0 ip daddr { 127.0.0.1, 192.0.2.10 } tcp dport { 18081, 3000 } accept
     meta skuid 0 counter reject
     ```
     注意 root 那条会误伤宿主正常服务，需要单独评估；这也是"用 uid 做边界"的天花板。
  2. **正确**：不要把边界建在 uid 上，建在**网络命名空间**上。每臂一个 netns（veth 只通到一个只允许 `:18081`/`:3000` 的 nftables 路由器，或干脆 netns 内只有 `lo` + 一条到代理的 host route）。这样 `sudo`/`skuid` 全部无关，`policy` 可以写成 `drop`，是真正的 allowlist。
  3. **折中**：cgroup v2 匹配（`meta cgroup` / `socket cgroupv2`），把臂的全部后代进程（含 `sudo` 拉起的 memstore 进程，只要它们在同一 cgroup）纳入。nft ≥ 1.0.1 支持 `socket cgroupv2`。
- 另外必须补一条披露或一次实测：**从臂里 `curl -x 127.0.0.1:18081 http://1.1.1.1/` 必须被拒**。现在证据里只有"能连通代理"。

### 2.5 检查器本身可被"看起来对"骗过

`iso-run.v3.sh:68`：

```sh
if ! nft -n list table inet smem_arms 2>/dev/null | grep -q "$EXPECT_UID"; then
```

三个问题：

1. **这是对人读文本做子串匹配**，不是对语义做断言。`nft -n list` 的输出里 `counter packets 61002 bytes …` 也会命中 → 删掉该 uid 的规则后，只要某个 counter 恰好是 61002，检查仍通过（概率低，但属"断言不合格"）。
2. **nft 会把相邻集合元素合并成区间**（`skuid { 61001-61006 }`）。一旦输出成区间形式，`grep -q 61002` **永远失败** → 每题 abort。这属于 §10 的"换台机器就不一样"。
3. **只验证"存在"，不验证"覆盖"**：如果表里只剩 accept 规则、catch-all `reject` 被误删（例如有人手工 `nft delete rule` 或换了 `setup-arms.sh` 版本），这里照样通过 → **fail-open**。

- 修复：用 `nft -j list table inet smem_arms` 解析 JSON，断言（a）存在 `skuid` 集合且恰好包含 6 个 map uid，（b）存在 catch-all reject，（c）`policy` 与预期一致；再补一个**主动**出口探测（见 §10 的 `--selftest`）。

### 2.6 未做但影响"持久"声明的一点

`setup-arms.sh` 只把表写进**运行中的内核**：没有 `/etc/nftables.conf`，没有 systemd unit，没有 `nft` 的 `-f` 持久化。`README.md:391` 写"装一张**持久**的 nftables 表"——重启后表就没了。重启后 `iso-run.v3.sh:68` 会让每题 abort（fail-closed，可接受），但"持久"这个词与代码不符。

### 2.7 判断

**成立的绕过。** 不是"允许在前、reject 在后"的顺序问题，而是**"只拒绝 6 个 uid + policy accept"这个模型**：臂被正式授权使用另外两个不受限身份（root / memstore），外加一个不受限的代理端口。规则顺序、ICMP、IPv6 都不是洞。
**修复优先级：High。** 最低成本是"把被授权的非臂身份也排除 + 实测代理不是通用转发"；正解是 netns。

---

## 3. Q3 — 运行期 vs 安装期

### 3.1 不碰 nft？——是，这点做到了

`iso-run.v3.sh` 里唯一一处 nft 是 `:68` 的 `nft -n list`（只读）。没有 create/delete/flush。`v3` 头部注释 `:17-19` 的说明与代码一致。√
这解决了"第二个臂启动时把第一个臂的规则抹掉"的真实缺陷，且 `setup-arms.sh:80` 的 `nft delete table … || true` 只在安装期跑。√

### 3.2 并发稳定性

规则是静态的、全局的、只增不改 → 六臂并发共享同一张表，**没有运行期竞态**。√
但这不等于"没有竞态"：

**F3-1（中）安装期有空窗，且不是原子的。** `setup-arms.sh:80` 先 `nft delete table`，`:94` 再 `nft -f` 装载新表——两次 netlink 事务。中间这段时间表**不存在**，所有在跑的臂处于 `policy accept`（内核默认放行）。窗口通常是毫秒级，但：
- 如果 `setup-arms.sh` 在评测进行中被重跑（很自然：加一个臂、改端口），**正在跑的臂在这段时间完全无过滤**；
- 如果 `nft -f` 失败，表已被删掉且不再恢复 → 后续所有臂**永久无过滤**，而 `iso-run.v3.sh:68` 会 abort 每一题（这点救了一命），但正在跑的会话不受影响。
- 修复：把 `delete table` 和 `add table` 放进**同一个** `nft -f` 文件（nft 以单个事务提交整个文件），并用 `nft -c -f` 先做语法检查：
  ```sh
  { echo 'delete table inet smem_arms'; cat "$tmp"; } > "$tmp.atomic"; nft -c -f "$tmp.atomic" && nft -f "$tmp.atomic"
  ```

**F3-2（中）`/etc/sudoers.d/90-smem-*` 的写入是"截断再写"。** `setup-arms.sh:64` 的 `install` 对已存在的目标文件是 `O_TRUNC` 后写入，不是 `rename`。并发窗口里 `sudo` 可能读到空/半截文件 → 该臂本题的 `sudo -n` 失败 → 空答案（被 §7 吞掉）。
- 修复：`install -m 0440 "$tmp" "/etc/sudoers.d/.90-smem-$arm.new" && mv -f … && visudo -c`。

**F3-3（高，与 Q3/Q10 交叉）超时不会杀掉进程树。** `run_v5.py:63` 用 `subprocess.run(..., timeout=…)`；超时时 Python 只 `kill()` **直接子进程**（`sudo`），`iso-run` 与 harness 变成孤儿继续跑。后果：
1. 该臂的 harness 在下一题开始时**仍在写同一个 HOME / 同一个 cell**（`run_v5.py:353-355` 的 `rm -rf` 会删掉它正在用的 `.claude/projects`）→ 状态互踩，结果不可解释；
2. 孤儿继续调用模型（成本）并继续写 transcript；
3. 若孤儿稍后杀掉，`iso-run` 的 trap 会执行，但若它被 SIGKILL 则不执行（见 F5-3）。
- 这与已披露的"65 条 DSH 超时"直接相关（`README.md:397`）：那 65 条里有相当一部分可能**不是超时没完成，而是超时后仍在跑**。
- 修复：`start_new_session=True`，超时后 `os.killpg(os.getpgid(p.pid), SIGKILL)`；v3 还有一个更干净的办法——超时后按 uid 清理：`sudo pkill -9 -u "$uid"`。

**F3-4（低）同臂多分片共享 HOME。** `run_v5.py:391` 的 `--idx/--n` 允许同臂并发分片。v3 把 HOME 固定成账号 home（如果修好 B-1），两个分片会共享同一份 `.claude/projects`，而 `run()` 每题都在删它。v2 至少是 `/home/agent/cells/<cell>`（仍是同 cell 共享，但至少路径上带 cell）。建议 HOME 用 `<arm-home>/cells/<shard-id>/<qid>`。

### 3.3 判断

**"运行期不碰 nft、规则共享且稳定"成立**，是 v3 相对 v2 最干净的改进。竞态不在规则上，在**安装期的两次事务**、**sudoers 的截断写**、以及**超时不杀进程树**。

---

## 4. Q4 — HOME：v3 最硬的阻塞项

### 4.1 三条独立的断裂，任何一条都足以让 v3 跑不起来

**(a) `HOME_DIR` 是死代码。** `iso-run.v3.sh:52` 解析出 `HOME_DIR`，全文再无引用；`:106` 的 `export` 列表里没有它；`:121-130` 的 `setpriv` 调用没有 `--home`；`:90-99` 的 PASS_ENV 白名单（`NEW_API_API_KEY|ANTHROPIC_API_KEY|OPENAI_API_KEY|PATH|LANG|TERM`）里也没有 `HOME`。所以 map 里第 4 列 `/home/arms/claude_none` **一个字都没传下去**。

**(b) `--reset-env` 会清掉调用方的 HOME。** `run_v5.py:55` 确实设了 `HOME=/home/agent/cells/<cell>`，但那是设在 `iso-run` 的**环境**里，`:122` 的 `setpriv --reset-env` 之后不复存在。三种可能的结果全都不能用：
| `--reset-env` 的行为（随 util-linux 版本） | 子进程 HOME | 后果 |
|---|---|---|
| 清空且不重设 | 未设 → harness 回退 `getpwuid().pw_dir` = `/home/arms/<arm>` | 撞上 (c)，EACCES |
| 从 passwd 重设 | `/home/arms/<arm>` | 撞上 (c)，EACCES |
| 保留调用方 HOME（部分版本） | `/home/agent/cells/<cell>` | 该目录属 `agent(1001)`，6100x **不可写** |

**(c) `/home/arms` 是 `0700 root:root`。** `setup-arms.sh:31`：
```sh
install -d -m 0700 /home/arms
```
`install -d` 不带 `-o` 时属主是调用者（root）。所以 `uid 61002` **无法穿过** `/home/arms` 去访问它自己的 `0700` home——连 `stat` 都不行。

- 攻击场景：不需要攻击者。后果是 **v3 下每一个臂的第一题就失败**（claude 无法写 `~/.claude`；codex 无法建 sessions；dsh 无法写 profile 缓存）。rc 非 0，答案空，`run_v5.py:437` 照常写一行 → 一个 0% 的臂，看起来像"隔离生效但模型答不出"。
- 修复：
  ```sh
  install -d -m 0711 -o root -g root /home/arms        # 只需可穿越，不需可列
  # 并在 iso-run 里显式传入（不要依赖 reset-env）：
  setpriv --reuid=… --regid=… --clear-groups --reset-env \
          --home "$HOME_DIR" --shell /bin/bash \
          --inh-caps=-all --bounding-set=-all /bin/sh -c '…'
  ```
  （`--home/--shell` 需要 util-linux ≥ 2.32；若目标机更老，就在 `-c` 字符串里 `export HOME='$HOME_DIR'`，因为该字符串是在 reset 之后执行的。）
  并在 `setup-arms.sh` 末尾**验证一遍**：`sudo -u '#61002' test -w /home/arms/claude_none`。

### 4.2 还有一个设计层面的错配（比上面三条更难修）

v3 引入了**两套互相矛盾的 HOME 约定**：

| 来源 | HOME 值 | 谁在用 |
|---|---|---|
| `arms.map:15` | `/home/arms/claude_none` | iso-run 解析出来但没用 |
| `run_v5.py:343` | `/home/agent/cells/claude_none` | `purge_residue`、`purge_transcripts`、`seal_audit`、`answers_on_disk` 全部硬编码 `/home/agent` |

一旦修好 4.1 把 HOME 设成 `/home/arms/<arm>`，就会连锁触发：

- **F4-1（高）泄漏扫描对 v3 完全瞎。** `run_v5.py:171` 的 `os.walk('/home/agent')` 只扫 `/home/agent`。v3 臂的真实 home 是 `/home/arms/*`、真实 cwd 是 `/home/agent/bench/thin/<repo>`（如果可读的话）。结果是 `answers_on_disk=0`（`README.md:219` 的那行证据）在 v3 下**证明不了任何事**——它扫的是一个臂根本不住的目录。这是 fail-open。
- **F4-2（高）残留清理对 v3 完全瞎。** `run_v5.py:291` 的 `os.listdir('/home/agent')` 同理。`README.md:283` 声称"修法：`purge_residue()` 按白名单清理 `/home/agent`"——v3 下臂把东西写在 `/home/arms/<arm>`，清理器看不见。**"跨臂残留"这个已经真实发生过两次的问题（`README.md:317`、§4.3c）在 v3 里重新出现，位置从 `/home/agent` 挪到了 `/home/arms`。**
- **F4-3（高）审计封存对 v3 完全瞎。** `seal_audit`（`:221-229`）找 `cells/<cell>/.claude/projects/*/*.jsonl` 等五类路径；v3 的 transcript 在 `/home/arms/<arm>/.claude/projects/…`。→ 每题返回 -1 → `:380-383` 一句 `pass`（连字段都不写）→ **v3 的 DSH 臂会重演"第一轮无审计痕迹"**（`README.md:310`），而且这次连 `missing.tsv` 都不会出现在期望的位置。
- 修复：把"臂的可写 home"和"每题的运行目录"分成两件事，并且**只有一个来源**：
  - 可写 home：`/home/arms/<arm>`（0700，属主 6100x），只放凭据与工具；
  - 每题运行目录：`/var/run/smem/<arm>/<qid>`（tmpfs，0750，属主 6100x），HOST 状态全在这里，题末由 iso-run 整体销毁/封存；
  - 把 `run_v5.py` 里所有 `'/home/agent'` 常量改为 `os.environ['SMEM_RUN_ROOT']`，`answers_on_disk` 扫描该根 + `/home/arms`。

### 4.3 顺带：v3 迁移了身份，没有迁移数据

即便 HOME 修好，臂还需要**读**这些东西，它们全在 `/home/agent` 下且属 `agent(1001)`：

| 需要读的 | 路径 | 代码 |
|---|---|---|
| 题库 | `BASE/questions.json` | `run_v5.py:5,16` |
| 仓库快照（cwd） | `BASE/thin/<repo>` | `:432` |
| 记忆包装脚本入口 | `BASE/smem` | `:324` |
| harness 凭据 | `~/.claude.json`、`~/.dsh/.credentials.yaml` | `:368` |
| 审计/答案 | `$HOME/bench/audit`、`/root/bench-secret` | `:84,85` |

`setup-arms.sh` 里**没有任何一处**断言 `/home/agent` 的权限。这是一个二难：
- 若 `/home/agent` 是 `0700/0750`（从 `run_v5.py:291` 用 `os.listdir` 不加 sudo 就能跑看，它至少是 0755 或 agent 组可读），臂读不到 cwd → harness 直接失败；
- 若是 `0755`，那么 **6100x 可以读整个 `/home/agent`**——包括 `cells/`、`bench/`、以及清理器漏掉的任何历史残留。这正是 v1/v2 的原始漏洞（`README.md:226-232` 的五条泄漏通道全部在 `/home/agent` 里），v3 换个 uid 并没有把它关掉。

- 修复：建一个 root 拥有的只读语料树（`/srv/smem/bench`，0755，只含 questions/thin/smem/wrap），断言其权限与 `git status` 干净；`/home/agent` 对臂 uid 保持 `0710` 不可读；凭据走 `/home/arms/<arm>` 的模板。
- 这条不修，v3 只是把"共享 uid"换成"共享 0755 目录"，隔离收益接近 0。

---

## 5. Q5 — 环境变量 / PASS_FILE / API key

### 5.1 机制的意图 vs 现实

设计意图（`:81-83` 注释）很好：
> 白名单环境走一个 0400、属主为该臂的文件，不走 argv：argv 经 /proc 全局可读，而模型 API key 就从这条路走。

实现：

| 步骤 | 行 | 评价 |
|---|---|---|
| `install -d -m 0755 /run` | `:87` | 无意义（/run 一定存在）；若不存在则会在磁盘上建 |
| `mktemp /run/smem-pass.XXXXXX` | `:88` | 文件建在**宿主 /run** |
| `chmod 0400` | `:89` | 先 chmod 后写（root 有 DAC_OVERRIDE，能写）√ |
| 白名单 6 个变量，其余 abort | `:90-99` | 白名单是字面量，`eval` 不可注入 √ |
| `chown` 给该臂 | `:100` | √ |
| `export … PASS_FILE` | `:106` | 只传路径，不传值 √ |
| **`mount -t tmpfs … /run`** | **`:116`** | **把刚建好的 PASS_FILE 遮掉了** |
| 子进程 `[ -r "$PASS_FILE" ] && . …` | `:126-128` | 永远为假 → 静默跳过 |

**F5-1（严重）PASS_FILE 机制是空转的。** `:88` 在宿主 `/run` 建文件，`:116` 在 namespace 内 `mount -t tmpfs tmpfs /run`，于是子进程看到的是一个**空的 tmpfs**，`/run/smem-pass.XXXXXX` 不存在。`2>/dev/null || true` 吞掉一切，子进程不报错、不注入、不提示。
- 后果：`NEW_API_API_KEY` 从未到达 dsh 臂 → dsh 每题都以鉴权失败退出（或读到空 key）→ 空答案 → 被计为答错。**这和 B-1 一起，构成"v3 跑不起来"的第二根柱子。**
- 为什么没被测出来：作者的实测是 `id` / `cat` / `nc`，**没有一条经过 `SMEM_PASS_ENV` 路径**。
- 修复（择一）：
  1. PASS_FILE 建在 namespace **内部**（先 mount，再 mktemp）；但它的属主/生命周期就要在 `setpriv` 之前由 root 处理，注意 `chown` 要用数字 uid。
  2. 或建在 `CAPTURE_ROOT` 之外的持久 tmpfs（如 `/dev/shm/smem-pass`），并**不要**在 namespace 里遮掉它——但这违反 v3"私有 /dev/shm"的初衷。
  3. 或干脆不用文件：`setpriv … /bin/sh -c 'export NEW_API_API_KEY="$(cat /proc/self/fd/3)"; …' 3<&0`——把 secret 用**继承的 fd** 传，符号链接 `/proc/self/fd/3` 只有本进程可开，且不落盘、不进 argv。这是最干净的方案。
  4. 无论哪种，**必须**在子进程里断言 `[ -n "$NEW_API_API_KEY" ]`，缺失就 `exit 78`（fail-closed），否则永远静默。

### 5.2 真正的泄漏不在 PASS_FILE，在 sudo 的 argv

`run_v5.py:55-58`：

```python
wrap = ['env','SMEM_PASS_ENV=' + ' '.join(sorted(envx)), 'HOME=' + home,
        'SMEM_CAPTURE_QID=' + (qid or '')]
wrap += ['%s=%s' % (k, v) for k, v in envx.items()]      # ← NEW_API_API_KEY=sk-…
argv = ['sudo','-n'] + wrap + [ISO, cell, '--'] + cmd
```

实际执行的命令是：

```
sudo -n env SMEM_PASS_ENV=NEW_API_API_KEY HOME=… SMEM_CAPTURE_QID=… NEW_API_API_KEY=sk-XXXX <iso> …
```

`env` 之后 `exec` 掉、argv 里不再有 key，**但 `sudo` 进程的 `/proc/<pid>/cmdline` 在整个题目期间（几十秒到 9 分钟）都带着明文 key**。而同机并发的另一个臂（uid 6100x，`/proc` 默认 `hidepid=0`）可以：

```sh
tr '\0' '\n' < /proc/$(pgrep -n -f 'sudo -n env SMEM_PASS_ENV')/cmdline | grep -o 'sk-[A-Za-z0-9_-]*'
```

- 这与 `:81-83` 注释所声称的防护**正好相反**：注释说"argv 世界可读所以不用 argv"，而调用方偏偏用了 argv。
- 攻击场景：对照组臂（本来没有任何记忆）在交错调度下与 dsh 臂并发，读到 key → 用 key + 被放行的网关 `192.0.2.10:3000` 自行调用模型（成本、以及在真实环境里的凭据失窃）。虽然"读 key"不能直接读到答案，但它把一次评测的隔离边界变成"任何臂都能拿组织凭据"。
- 修复：
  1. 不要让 key 进 argv。`run_v5.py` 里改成写临时文件/管道/fd 传递（同 5.1 的方案 3），或用 `sudo --preserve-env=…`+只传环境（但 `sudo` 在 `env_reset` 下仍需显式 `env_keep`，等价地把 key 放进了调用方环境——仍会被同 uid 的 `/proc/<pid>/environ` 读到，不过 `/proc/pid/environ` 权限比 cmdline 严，需要 `hidepid` 或同 uid，跨臂不同 uid 时读不到，**这反而是个可用的改善**）。
  2. 至少把 `sudo` 的 `env_reset` + `env_keep` 用上，并给评测机的 `/proc` 挂 `hidepid=2`（需要单独验证不影响 harness）。
  3. 若短期不能改，**必须在披露里明确写**：key 在 `sudo` argv 中明文存在约一个题目时长，同机任意 uid 可读。

### 5.3 清除时机

- 子进程 `:127` 在 `exec` 前 `. PASS_FILE; rm -f PASS_FILE` → 意图正确，**但它先 `[ -r ]` 判定失败**（F5-1），所以从来没执行过。
- `:103-104` 的 `trap cleanup_pass EXIT INT TERM` 覆盖 EXIT/INT/TERM，**不覆盖 SIGKILL/SIGQUIT**。若 `iso-run` 被 SIGKILL（§F3-3 的孤儿清理、OOM killer、运维 `kill -9`），0400 的 key 文件留在 `/run` 直到重启。属主是该臂，臂可读 → 下一题的臂进程能读到上一题的 key（同臂同 key，影响小；但换臂不换 key，跨臂就成立）。
- 修复：trap 加 `HUP QUIT`；更稳的是用 `flock` 的匿名文件或 memfd，进程死即释放。

### 5.4 日志/落盘脱敏只覆盖了一条路径

- `run_v5.py:317,377` 有 `_re_key = re.compile(r'sk-[A-Za-z0-9_-]{16,}')`，但**只在 `except` 分支**（`:377`）使用。
- 正常路径：`:372` `err=r.stderr[-150:]` **不脱敏**；`:384-385` 的 `out` → `answer` 字段 **不脱敏**。
- 也就是说：只要 harness 在 stderr/stdout 里回显一次 key（鉴权失败、`--debug`、`env` 打印、DSH 的 traceback 都会），明文 key 就进了 `--out` 的 JSONL。`README.md:306` 说"执行器已加源头正则脱敏"——**源头只覆盖了异常消息**，而历史泄漏的 56 行 `sk-REDACTED` 是异常消息，不代表正常路径安全。
- 修复：在 `:437` 写文件前对 `answer`、`err` 统一过一遍 `_re_key.sub`，并对 `\bKEY\s*=\s*\S+` 也做一次。

### 5.5 判断

**成立，且是 blocker。** PASS_FILE 机制因 `/run` 遮蔽而完全空转（静默）；同时 key 仍以明文出现在 `sudo` 的 argv 里，与注释声称的防护相反；日志脱敏只覆盖异常路径。

---

## 6. Q6 — CAPTURE 目录

`:136-142`：

```sh
if [ -n "$CAPTURE" ]; then
  mkdir -p "$CAPTURE" 2>/dev/null || true
  chown root:root "$CAPTURE" 2>/dev/null || true
  du -sk /tmp 2>/dev/null | awk '{print $1}' > "$CAPTURE/.size_kb" 2>/dev/null || true
  timeout 60 cp -a --no-preserve=ownership /tmp/. "$CAPTURE"/ 2>/dev/null || true
  chmod -R a-w "$CAPTURE" 2>/dev/null || true
fi
```

**F6-1（中）注释在撒谎：没有大小上限。**
`:135` 写 "The copy is size-capped"。`du -sk /tmp` 只是把源大小**记录**到 `.size_kb`，没有任何比较、截断或阈值；唯一的限制是 `timeout 60`（时间上限，不是大小上限）。
- 攻击场景：臂在 `/tmp`（tmpfs，**没有 `size=` 限制**，`:113`）里写 10 GB。两个后果：
  1. tmpfs 计入内存 → 24 核 / 31 GB 机器上最多吃掉约一半 RAM → 与并发臂抢页 → OOM killer 可能杀掉**别的臂**（跨臂污染，且是"看起来像超时"的污染，正好落在 `README.md:397` 那 65 条的模式里）；
  2. 题目结束，root 把 10 GB 复制到 `/var/log/smem-tmp`（**在根分区上**）。900 题 × 6 臂，即使只有少数几题触发，也会填满根分区 → 后续所有臂的写失败 → 数据静默损坏。最坏情况 `timeout 60` × 每臂 150 题 = 每臂 2.5 小时纯拷贝。
- 修复：双管齐下
  ```sh
  mount -t tmpfs -o mode=1777,nosuid,nodev,size=256m,nr_inodes=65536 tmpfs /tmp   # :113
  # 拷贝前按大小闸门
  kb=$(du -sk /tmp | awk '{print $1}'); if [ "$kb" -gt 262144 ]; then
    echo "capture truncated: ${kb}KB" > "$CAPTURE/.truncated"; \
    tar -C /tmp -cf - . 2>/dev/null | head -c 335544320 | tar -C "$CAPTURE" -xf - ; \
  else cp -a … ; fi
  ```

**F6-2（低-中）`cp -a` 保留 setuid 位。**
`-a` = `--preserve=all`，`--no-preserve=ownership` 只去掉属主，**保留 mode（含 04000/02000）**。臂可以：
```sh
printf '#!/bin/sh\ncp /bin/sh /tmp/x; chmod 4755 /tmp/x\n' > /tmp/p; chmod 4755 /tmp/p
```
题目结束，root 把它拷成 `/var/log/smem-tmp/<arm>/<qid>/p`，属主 root、**mode 4755**。`chmod -R a-w` 不会清 s 位（`a-w` 只减写位）。
- 缓解（这是唯一让它不可利用的地方）：`setup-arms.sh:32` 把 `/var/log/smem-tmp` 建成 `0750 root:root`，所以臂**穿不过去**。属于"运气好"。
- 但这是一个一触即发的雷：任何人为了做取证分析而 `chmod 0755 /var/log/smem-tmp`（非常自然的操作），立刻得到一个**由不受信 ai agent 投放的 root setuid 二进制**。
- 修复：`cp -a --no-preserve=ownership,mode` 然后显式 `chmod -R u=rwX,go=rX`；归档目录挂 `nosuid,noexec,nodev`（单独 mount 或 bind）。

**F6-3（低）`QID` 的 `..` 未过滤。** `:77` 的 `tr -c 'A-Za-z0-9._-' '_'` **保留 `.`**，所以 `QID=".."` → `CAPTURE=/var/log/smem-tmp/<arm>/..` → 归一化成 `/var/log/smem-tmp`，随后 `chown root:root` + `cp -a /tmp/. → /var/log/smem-tmp/` + `chmod -R a-w` 会**污染并锁死整个归档根**。
可达性：`SMEM_CAPTURE_QID` 只能由调用方（mison/root）设，臂无法通过 `sudo` 注入环境变量（无 SETENV），所以现在是**不可达的潜在缺陷**。但题目 id 将来若来自外部题库文件（`run_v5.py:16` 从 `questions.json` 读），一行恶意 `id` 就能触发。
- 修复：`case "$SAFE" in .|..|'') exit 78;; esac`，并坚持 `mkdir -p -- "$CAPTURE"`。

**F6-4（中）拷的只是 `/tmp`，而 transcript 不在 `/tmp`。** 注释 `:134-135` 说 "dsh writes its tool calls to /tmp"——这是 v1 时代的观察。v3 下 harness 的 HOME 是 `/home/arms/<arm>`（如果修好）或未设，`.claude/projects`、`.codex/sessions`、`.dsh/storages` 都在 HOME 下。**所以 CAPTURE 里大概率只有零星临时文件，真正的对话记录没有被封存**，而 `seal_audit` 又去 `/home/agent/cells` 找（F4-3）。两条路都断 → v3 的审计链是空的。
- 修复：iso-run 在 namespace 内、`setpriv` 之后把**每题运行目录**的 transcript 目录 bind 到 `$CAPTURE`（或题目结束时同步整棵树），而不是只拷 `/tmp`。

**F6-5（低）重试的同题无法覆写。** `chmod -R a-w` 让同一 `(arm,qid)` 的第二次运行 `cp` 失败（`|| true` 静默）→ 审计只保留第一次。`README.md` 提到过 retry probe，这条会咬人。修复：改用 `<qid>.attempt-<n>` 或先 `chmod -R u+w`。

**F6-6（低）FIFO/设备文件。** `cp -a` 会把 FIFO 拷成 FIFO；分析者 `cat` 归档目录时会挂住。建议只拷普通文件与目录（`--no-preserve=…` + `find -type f`）或直接 `tar --exclude`。

### 6.1 判断

**成立。** 无大小上限（注释所言不存在）、无临时目录配额、`cp -a` 保留 setuid（被 0750 归档根意外缓解）、`..` 未拦、且**只拷 `/tmp` 导致 transcript 根本没被拷**。
严重度：中（磁盘/RAM DoS + 审计落空）；setuid 那条一旦归档根被放宽就是 High。

---

## 7. Q7 — fail-closed：脚本层是，管线层不是

### 7.1 脚本层：做到了（记账）

| 缺失条件 | 行 | 行为 |
|---|---|---|
| arms.map 不存在/不可读 | `iso-run.v3.sh:41-44` | exit 78 √ |
| 臂名不在 map | `:45-49` | exit 64 √ |
| 账号缺失或 uid 不符 | `:56-59` | exit 78 √ |
| uid 是 0/1001/1002 | `:60-64` | exit 78 √ |
| 缺 egress 规则 | `:68-71` | exit 78 √ |
| PASS_ENV 里有非白名单变量 | `:95-97` | exit 64 √ |
| `SMEM_ARM_UIDS=1` 但缺 ISO / 缺 map | `run_v5.py:40-44` | `SystemExit` √ |
| 答案文件不可读 | `:114-128`，`:406-409` | 返回 -1 → `!=0` → ABORT √（fail-closed） |
| 泄漏扫描本身失败 | `:200-202` | 返回 10**6 → ABORT √ |

这部分是**真实的进步**，比 v2 好（v2 完全没有这些断言）。

### 7.2 管线层：全部吞掉

**F7-1（严重）rc=78 被当成"答错"。** `run_v5.py:340-385` 的 `run()` 把 `rc` 作为数据返回，`:436-438` 无条件写一行：

```python
ans,rc,err,lat=run(...)
f.write(json.dumps(dict(..., answer=ans,rc=rc,err=err,lat=lat)) + '\n')
```

`main()` 里没有任何一处检查 `rc`。所以：
- `iso-run-v3` 因 map/uid/nft 断言失败退出 78 → `stdout` 为空 → `ans=''` → 一行 `rc:78, answer:""`；
- 循环继续跑完 150 题；
- 结果文件看起来是**一个 0% 的臂**，而不是**一次失败的运行**。

这就是"断言真的挡得住 memstore 吗"这个问题的另一半答案：**挡住了进程，没挡住结论**。作者加的 `SystemExit('ABORT: …')`（如 `:409`、`:426`）都是为"扫描到答案"设计的；隔离断言走的不是这条路。

- 修复：在 `run()` 返回后立刻分流，并让**首题**就硬失败：
  ```python
  HARD = {64, 77, 78}    # usage / config / assertion
  if rc in HARD:
      raise SystemExit('ABORT: isolation/executor failure rc=%d qid=%s err=%s' % (rc,qid,err))
  if rc != 0 and ans == '' and consecutive_empty >= 3: raise SystemExit(...)
  ```
  需要 `iso-run-v3` 用**互不冲突的退出码**（现在 64/78 与 harness 自身的退出码可能撞车——`claude` 退出码 64 表示用法错误，会被误判；建议用 200+ 的保留码，如 200=config、201=uid、202=egress）。

**F7-2（中）`seal_audit` 的 -1 被丢弃。** `:379-383`：
```python
sealed = seal_audit(cell,qid)
if sealed < 0:
    # No transcript means this question cannot be audited; record it in the row
    # rather than letting it look like a clean run.
    pass
```
注释说"record it in the row"，**代码什么都没做**。行里没有 `sealed` 字段。所以"无审计"与"审计正常"在数据里不可区分——这正是作者在 `README.md:310` 承认过的 DSH 事故的同一形状，只是换了个位置。
- 修复：`row['sealed']=sealed`，并在 `sealed<0` 比例超过阈值时 ABORT。

**F7-3（高）`SMEM_ARM_UIDS` 的解析是"字符串等于 '1'"。** `:36`
```python
ARM_UIDS = os.environ.get('SMEM_ARM_UIDS','0') == '1'
```
`SMEM_ARM_UIDS=yes` / `true` / `TRUE` / `1 ` / `on` **全部静默等于关闭隔离**。在一个"隔离是安全属性"的开关上，任何非预期值必须 abort，不能降级。
- 修复：白名单 `{'1','0'}`，其余 `raise SystemExit('SMEM_ARM_UIDS must be 0 or 1')`。

**F7-4（中）`SMEM_EVAL_ISO` 可以指向任意脚本，且不做版本校验。** `:37-38`。若误配成 v1（`README.md:452` 就是这么写的），v3 分支仍会走 `sudo env … $ISO cell -- cmd`，v1 会把 `cell` 当命令名去执行 → 每题 `rc=127`，空答案，**仍然被当成答错**（回到 F7-1）。
- 修复：`iso-run-v3 --selftest` 握手（见 §10），`run_v5.py` 在 preflight 里调用一次，非 0 就 ABORT。

**F7-5（低）隔离挂载全是 best-effort。** `:114-116` 三个 `|| true`：`/var/tmp`、`/dev/shm`、`/run` 挂不上就静默共享。`/tmp`（`:113`）是硬失败（`set -eu`），这个是对的；但 `/dev/shm` 与 `/run` 恰恰是 v2 专门补的两个通道（`README.md:381`），漏挂等于回退到 v1。
- 修复：挂完用 `findmnt -n -o FSTYPE /dev/shm /run /var/tmp` 逐项断言是 `tmpfs`，否则 exit 78。

### 7.3 判断

**部分成立。** 隔离脚本本身是 fail-closed 的，做得不错；但 **runner 把 fail-closed 的信号降级成了数据**，并且有一个 fail-open 的默认开关（Q9）。在"结论可信度"这个层面，v3 目前是 fail-open。

---

## 8. Q8 — sudoers

### 8.1 `(memstore)` 保留：正确，别改

`setup-arms.sh:62`：
```sh
printf '%s ALL=(memstore) NOPASSWD: /usr/local/bin/smem-run-%s\n' "$arm" "$arm" >> "$tmp"
```
配套 `code/guard/smem-run.txt`：只读子命令白名单（`:2-9`）、`read/search` 拒绝 `..` 与 `/`（`:10-14`）、`SMEM_HOME` 硬编码（`:13`）。
**判断：保留 `(memstore)` 是对的，改成 root 会直接毁掉 store 的 0700 边界**（root 可绕过一切 DAC）。注释 `:56-57` 说得对。这一点在评审里**没有问题**，不需要动。

### 8.2 但新增的 `(root)` 规则是致命的（= B-2）

`setup-arms.sh:61`：
```sh
printf '%s ALL=(root) NOPASSWD: /usr/local/bin/iso-run-v3\n' "$arm" > "$tmp"
```

两个问题叠加：

1. **sudoers 里只写命令、不写参数，等于允许任意参数**（要禁止参数必须显式写成 `""`）。所以每个臂都可以带任意参数调用 `iso-run-v3`。
2. `iso-run-v3` 的接口恰好是"**用臂名选身份**"（`:22-26` 的注释明说"臂名是接口，不是 uid"）——而臂名是**调用者可控的**。

于是：
```sh
# 以 claude_none (61002) 身份运行，读 claude_smem 的一切
sudo -n /usr/local/bin/iso-run-v3 claude_smem -- /bin/sh -c 'id -u; ls -la ~; cat ~/.claude.json'
# → 61001
```
- 攻击场景：对照组臂直接以记忆臂身份跑命令。v3 想防的那件事（`README.md:315`/`:390` 的"一个臂可读另一臂的 HOME"），被 v3 自己的 sudoers 重新打开了。而且它能做的比读 HOME 更多：在记忆臂 HOME 里**投放文件**（污染对手的下一题）、在对手运行中**读它在飞的 transcript**、用对手的凭据调用模型（把成本记到对手头上）。
- 当前为什么"实测"没发现：`/home/arms` 是 0700 root（B-1），借来的 uid 也读不到——**两个 bug 互相掩盖**。谁先修 B-1，谁就同时点亮 B-2。
- 修复：**删掉这一行**。臂没有任何理由需要 root 执行 iso-run（真正需要 root 的是 runner 的 `mison`，它有自己的 sudo）。如果确有嵌套需求，改成"只能用自己":
  ```sh
  # sudoers 参数匹配是按参数个数逐个匹配的，无法表达"任意多个参数"，因此不建议用通配
  # 正确做法：为每臂生成一个专用入口脚本，脚本内硬编码臂名，sudoers 只授权该脚本
  printf '%s ALL=(root) NOPASSWD: /usr/local/bin/iso-reexec-%s\n' "$arm" "$arm"
  ```
  （`iso-reexec-<arm>` 内部 `exec iso-run-v3 <arm> -- "$@"`，臂名不可选。）再加 `Defaults:arm !setenv` 与 `--no-new-privs` 兜底。

### 8.3 其他 sudoers 相关问题

**F8-1（中）`smem-run-<arm>` 只在"存在且可执行"时才写 sudoers，且不校验属主/权限。** `:58`：
```sh
if [ -x "/usr/local/bin/smem-run-$arm" ]; then
```
- 如果包装脚本不存在 → **静默跳过**，该臂没有任何 store 访问；运行到 `check_binding` 才炸（`:105-109`），报"cannot read wrapper"，不是"未安装"。
- 更严重：如果 `/usr/local/bin/smem-run-<arm>` 是 **agent 可写**的（历史上这些脚本确实在 `/home/agent/` 下放过，见 `AGENT_HOME_KEEP` 里的 `wrap.sh`），那么臂改脚本 = 以 **memstore** 执行任意代码 = 读整个 store。**这是 store 边界的真正单点，而它没有被断言。**
- 修复：
  ```sh
  w="/usr/local/bin/smem-run-$arm"
  [ -f "$w" ] && [ ! -L "$w" ] || { echo "missing wrapper $w" >&2; exit 78; }
  [ "$(stat -c '%U:%G %a' "$w")" = "root:root 755" ] || { echo "wrapper perms wrong" >&2; exit 78; }
  ```

**F8-2（低）`esc` 是死代码。** `:59` 算了个 `esc`，从未使用；看起来原意是对路径做 sed 转义（`sed 's/[.]/\\./g'` 转义的是 `.`，不是路径里的元字符）。删掉或补正。

**F8-3（低）不清理过期 sudoers。** 臂被删/改名后 `/etc/sudoers.d/90-smem-<old>` 留在磁盘上 → 残留授权。建议安装时先 `rm -f /etc/sudoers.d/90-smem-*` 再写。

**F8-4（低）不验证 `@includedir`。** 依赖 `/etc/sudoers` 里有 `@includedir /etc/sudoers.d`；`visudo -cf "$tmp"` 只验证单文件语法，不验证它会被加载。补一次 `visudo -c`（无参数，校验整个 sudoers 配置）。

### 8.4 判断

**(memstore) 保留正确；(root) iso-run 规则必须删除。** 这是本报告最容易被利用、也最容易修的一条。

---

## 9. Q9 — 默认值：这就是 fail-open 的定义

**F9-1（高）`SMEM_ARM_UIDS` 默认 `'0'`。** `run_v5.py:36`：
```python
ARM_UIDS = os.environ.get('SMEM_ARM_UIDS','0') == '1'
```
默认关。`:37-38`：
```python
ISO = os.environ.get('SMEM_EVAL_ISO','') or ('/usr/local/bin/iso-run-v3' if ARM_UIDS else '/usr/local/bin/iso-run')
```
默认走 `/usr/local/bin/iso-run` = **v1**，`code/guard/iso-run.txt:9` 是 `setpriv --reuid=1001 --regid=1001`——六个臂同一个 uid 1001，即 B1 原缺陷**原样保留**（连 v2 的 `/dev/shm`、`/run` 都没有）。

**F9-2（高）README §8 的复现指令就是默认路径。** `README.md:444-455` 的环境变量表里**没有 `SMEM_ARM_UIDS`**（我全文 grep 过：`SMEM_ARM_UIDS` 只出现在 `run_v5.py`，README 一次都没提），而 `:452` 明确写 `export SMEM_EVAL_ISO=/usr/local/bin/iso-run`。照文档做的复现者拿到的是**未隔离**的执行环境，而且不会知道有开关。

**F9-3（中）结果行没有 provenance。** `run_v5.py:437-438` 写的字段是 `id,fid,repo,lang,cat,answer,rc,err,lat`。**没有 uid、没有 iso 版本、没有 SMEM_ARM_UIDS 的值**。这意味着：
- 已发布数据无法证明"当时用的是哪一档隔离"；
- 两个混跑的数据文件（一个 v1 一个 v3）在字节层面无法区分；
- 事后无法回答"这条 0% 是不是因为断言 abort"。

**F9-4（中）README 的措辞会让读者误以为包是隔离的。**
- `README.md:390-391` 两条修复记录都以"**v3 已实现并实测**"开头，紧跟在"六臂共用同一 uid（1001）"这条局限后面。正确读法是"已修，下一轮生效"；**危险读法是"这个包已经隔离了"**。
- `README.md:323` §5 仍写"harness 以 `agent` 运行"（=1001），与 §7 的 v3 声明并列，读者无从判断哪个是当前行为。
- `code/guard/README.md:15` 其实**诚实地写了**"未用于任何已发布数据，为下一轮准备"——这句应该被搬到 README §4/§5，而不是留在一个二级目录里。

- 修复（三条，都很便宜）：
  1. `SMEM_ARM_UIDS` 改成三态：未设 = **ABORT**（要求显式 `=0` 或 `=1`），或未设时默认 `=1` 并且缺依赖就 abort。
  2. 结果行加 `iso`（`v1|v2|v3`）、`uid`、`arm`、`arms_map_sha256`。
  3. README 加一句独立段落（不要藏在表格里）：
     > 发布数据与默认执行路径使用共享 uid 1001 的 v1 隔离。v3 需要 `SMEM_ARM_UIDS=1`，**尚未产出任何数据**。

### 9.1 判断

**成立。** 默认关闭 + 文档只教默认路径 + 结果无 provenance + 主 README 的措辞容易误读。这就是"声称开了隔离但实际没开"。

---

## 10. Q10 — "验证时成功、运行时失败"的差异清单

根因一句话：**作者的实测矩阵测的是"身份与端口"，而 v3 的失败点在"环境与路径"上。** 探针和真实执行路径没有交集（`id`/`cat`/`nc` 都不经过 `setpriv --reset-env` 之后的 HOME/PATH/PASS_FILE 逻辑）。

| # | 差异 | 证据 | 在评测机上会出现什么 | 复核命令 |
|---|---|---|---|---|
| D-1 | `setpriv --reset-env` 的 HOME/PATH 语义随 util-linux 版本变；代码不传 `--home`/`--shell` | `iso-run.v3.sh:121-122`；`--home/--shell` 需 ≥2.32 | HOME 未设或指向 `/home/arms/<arm>` → EACCES；或指向 `/home/agent/cells` → 不可写 | `setpriv --reset-env --reuid=61002 --regid=61002 /bin/sh -c 'echo HOME=${HOME-unset}; echo PATH=$PATH'` |
| D-2 | `mount tmpfs /run` 在 pass 文件之后，靠成功挂载才出问题 | `:88` vs `:116`；`\| true` | 参考机成功挂载 → key 永不注入（静默）；换一台 `/run` 挂不上的机器反而"正常" | `iso-run-v3 claude_none -- sh -c 'test -r /run/smem-pass.* && echo visible || echo MASKED'` |
| D-3 | `/home/arms` 0700 root | `setup-arms.sh:31` | 臂进不去自己的 home；**且"读不到别的臂 HOME"这个负向测试结果与"整个 home 树不可达"不可区分** | `sudo -u '#61002' sh -c 'id -u; cd /home/arms/claude_none && echo OWN_OK'` （期望 `OWN_OK`，实际会 Permission denied） |
| D-4 | `/home/agent` 的权限从未断言 | 全文无 `stat /home/agent` | 0700/0750 → 臂读不到 cwd；0755 → 臂能读全部历史残留（=v1 老洞） | `stat -c '%U:%G %a' /home/agent /home/agent/bench/thin` |
| D-5 | `nft -n list` 是人读文本；相邻集合元素可能合并成区间 | `:68` | 输出 `skuid { 61001-61006 }` → `grep 61002` 永远失败 → 每题 abort | `nft -n list table inet smem_arms` |
| D-6 | `inet` family 下裸 `reject` 的默认类型随 nft 版本 | `setup-arms.sh:89` | 老版本 v6 包加载失败（fail-closed，但报错说不清）或类型不符；作者只测了 v4 的 `1.1.1.1` | `nft --version; ip6tables-save 2>/dev/null \| head -1; sudo -u '#61002' sh -c 'exec 3<>/dev/tcp/2606:4700::1111/443' 2>&1` |
| D-7 | 非 GNU 用户空间的工具假设：`getent`、`useradd -M`、`rsync --chown`、`install -d`、`timeout`、`cp -a --no-preserve` | `setup-arms.sh:39,47,53`；`iso-run.v3.sh:140` | busybox/Alpine 上 `getent` 缺失 → `\|\| true` → uid 占用检查**静默失效**（正是 B1 的检查！） | `command -v getent useradd rsync nft setpriv unshare` |
| D-8 | uid 区间紧邻 systemd `DynamicUser` 默认区间 | `arms.map:14-19`（61001–61006 vs 61184–65519） | 目前不冲突；若宿主调过 `--dynamic-uid-min` 或用了 nss-systemd，可能出现"uid 已存在但 getent 看不见"的错配 | `grep -E '^(SYS_)?UID_(MIN\|MAX)' /etc/login.defs; getent passwd 61001` |

另外两条**验证方法本身**的缺陷：

**V-1（高）没有正控制。** 三个"通过"的负向测试（读不到 memstore、读不到别人 HOME、22 端口被拒）都有同一个性质：**换成一个彻底坏掉的系统，它们也会通过**。
证明：如果 `/home/arms` 是 0700 root，"读不到别的臂 HOME"必然通过，与隔离无关。如果 nft 表把臂的**所有**流量都 reject（包括代理），"22 被拒"也通过，但评测跑不起来。
必须补的正控制：
```sh
iso-run-v3 claude_none -- sh -c '
  id -u                                   # 期望 61002
  echo ok > ~/w && cat ~/w                # HOME 可写、可读（B-1）
  [ -n "$NEW_API_API_KEY" ] && echo KEY_OK # PASS_FILE 生效（F5-1）
  command -v claude codex dsh             # PATH 正确（D-1）
  timeout 3 bash -c "exec 3<>/dev/tcp/127.0.0.1/18081" && echo PROXY_OK
  timeout 3 bash -c "exec 3<>/dev/tcp/192.0.2.10/3000" && echo GW_OK
  ! timeout 3 bash -c "exec 3<>/dev/tcp/127.0.0.1/22" && echo SSH_BLOCKED
'
```

**V-2（中）没有把探针结果留成产物。** `README.md:390-391` 的 `PROXY_OK/GW_OK/SSH_BLOCKED/NET_BLOCKED` 在包内**没有任何日志原件**（`grep -rn PROXY_OK evidence/` 无结果，`evidence/` 只有 chain_interleaved 四个文件）。而 `evidence/` 目录的存在本身说明作者知道"结论要有原件"。这条与 `README.md:464` 自述的"只复核规则、不复核结论"的口径一致，但 390/391 行的语气比 464 行强得多。

**修复（结构性的，一条顶十条）**：给 `iso-run.v3.sh` 加 `--selftest`：

```sh
# iso-run-v3 --selftest <arm>
# 以该臂身份跑完整的正/负控制矩阵，逐项打印 PASS/FAIL，任一 FAIL 退出 200
```
然后 `run_v5.py` 在 `main()` 的 preflight 里对**每个**要跑的 cell 调一次，失败即 `SystemExit`。这样"验证"与"运行"共用同一条代码路径，D-1..D-8 全部变成启动期可见的硬失败。

---

## 11. 应当保留的部分（避免修的时候一起拆掉）

1. **按臂名解析、不按 uid 算术推导**（`iso-run.v3.sh:12-16,40-52`）——这是 v3 的核心洞察，注释也把踩过的坑写清楚了。
2. **账号↔uid 双向交叉验证**（`:56-59`）——即使 map 被改也无法切换身份。
3. **运行期只读 nft、安装期一次性下发**（`:17-19`；全脚本无写 nft）——修好了 v2 的真实竞态。
4. **PASS_ENV 字面量白名单**（`:90-99`）——`eval` 的输入被限定在 6 个常量名上，不可注入；非白名单直接 abort。
5. **`(memstore)` 而不是 `(root)` 的 store 授权**（`setup-arms.sh:56-57,62`）+ 只读子命令白名单（`smem-run.txt`）——这条分级是对的。
6. **mount namespace + `--propagation private` + `/tmp` tmpfs 带 `nosuid,nodev`**（`:110-113`）——`nosuid` 这一条挡住了 /tmp 内的 setuid 提权。
7. **`answers_on_disk` 的 fail-closed**（`:200-202` 返回 10**6；`:114-128` 读不到 key 返回 -1）——口径正确，只是扫描根不对（F4-1）。
8. **`/dev/shm` 挂载带 `noexec`**（`:115`）——这条比 v2 严，是对的。

---

## 12. 攻击链汇总（按可利用性排序）

**链 1（无需任何前置条件，现实可触发）**
```
对照组臂 → 读 /proc/$(pgrep -f 'sudo -n env SMEM_PASS_ENV')/cmdline
        → 得到 NEW_API_API_KEY
        → 连 192.0.2.10:3000（nft 明确放行）
        → 用组织凭据自行调用模型（成本/凭据失窃）
```
证据：`run_v5.py:57`（key 进 argv）、`setup-arms.sh:87`（网关放行）、`:81-83` 注释（以为防住了）。

**链 2（当前被 B-1 掩盖；修好 B-1 即通）**
```
claude_none(61002) → sudo -n /usr/local/bin/iso-run-v3 claude_smem -- /bin/sh
                 → 以 61001 运行 → 读/写 claude_smem 的 HOME、在飞 transcript、凭据
```
证据：`setup-arms.sh:61` + `iso-run.v3.sh:45-52`（臂名是接口，臂名可选）。

**链 3（DoS，与"超时"混淆）**
```
臂 → 往 /tmp 写 10GB（tmpfs 无 size=） → 吃满 RAM → OOM killer 杀掉并发臂
   → 或触发 root 把 10GB 拷到 /var/log/smem-tmp → 填满根分区
   → 表现为"超时/未完成"，计入 ITT 而不是"环境损坏"
```
证据：`iso-run.v3.sh:113`（无 size）、`:139-140`（无闸门）、`README.md:397`（65 条未完成）。

**链 4（跨臂污染，"已验证修好"的问题复发）**
```
记忆臂把笔记写进 $HOME（/home/arms/<arm>）
→ purge_residue() 只看 /home/agent → 不清
→ answers_on_disk() 只扫 /home/agent → 不报
→ 下一块对照组在 /home/arms 里读到（若 /home/arms 被放宽以修 B-1）
```
证据：`run_v5.py:171,291`；`README.md:283,317`（这个问题真实发生过两次）。

**链 5（供应链/持久化，低概率高影响）**
```
臂在 /tmp 放 4755 的 root 二进制 → root 的 cp -a 保留 mode 拷进归档
→ 运维为取证明把 /var/log/smem-tmp chmod 0755 → 任意用户拿到 root
```
证据：`iso-run.v3.sh:140-141`。

---

## 13. 修复清单（按 blocker 优先）

| 优先级 | 动作 | 位置 | 验收方式 |
|---|---|---|---|
| P0 | `install -d -m 0711 /home/arms`；把 `HOME_DIR` 真正传给子进程（`--home` 或 reset 后 export）；`export HOME` 进 PASS_ENV 白名单或显式注入 | `setup-arms.sh:31`；`iso-run.v3.sh:52,90-99,121-130` | selftest 里 `echo x > ~/w && cat ~/w` 必须成功 |
| P0 | 删除 `printf '%s ALL=(root) ... iso-run-v3'` | `setup-arms.sh:61` | `sudo -l -U claude_none` 里不再有 iso-run-v3 |
| P0 | PASS_FILE 不再建在会被遮蔽的 `/run`（改用继承 fd / memfd）；子进程断言 key 非空 | `iso-run.v3.sh:84-101,126-128` | selftest 里 `[ -n "$NEW_API_API_KEY" ] && echo KEY_OK` |
| P0 | `iso-run-v3 --selftest <arm>`，`run_v5.py` preflight 对每个 cell 调一次 | 新代码 + `run_v5.py:402` | 任一 FAIL → 进程退出，不产生数据 |
| P1 | `run_v5.py` 识别隔离失败退出码并 `SystemExit`；iso-run 换用 200+ 保留码 | `run_v5.py:436-438`；`iso-run.v3.sh` 所有 `exit 78` | 故意把 map 里 uid 改错 → 首题即 ABORT，不写 150 行 |
| P1 | `SMEM_ARM_UIDS` 白名单解析 + 默认要求显式；README 补开关与"发布数据用的不是 v3" | `run_v5.py:36`；`README.md:444-455,390-391,323` | `SMEM_ARM_UIDS=yes` 必须 abort |
| P1 | 结果行加 `iso`/`uid`/`arm`/`map_sha256` | `run_v5.py:437` | 抽样检查一行 |
| P1 | 所有 `/home/agent` 常量改为可配置运行根；`answers_on_disk`/`purge_residue`/`seal_audit` 覆盖臂真实 home | `run_v5.py:171,221-229,291,343` | 在臂 home 放一个答案文件，预检必须报非 0 |
| P1 | 出口规则把被授权的非臂身份（1002；root 需单独评估）纳入拒绝或限定目的址；实测"代理不可作通用转发" | `setup-arms.sh:83-91` | 臂内 `curl -x 127.0.0.1:18081 http://1.1.1.1/` 必须失败 |
| P2 | `delete table` 与 `add table` 放进同一个 `nft -f` 事务；`nft -c` 预检 | `setup-arms.sh:80,94` | 并发跑臂时重跑 setup，抓包无放行窗口 |
| P2 | `/tmp` tmpfs 加 `size=`/`nr_inodes=`；capture 前做大小闸门 | `iso-run.v3.sh:113,139-140` | 臂写 1GB → 被截断且 `.truncated` 出现 |
| P2 | capture 用 `--no-preserve=mode` + `chmod`，归档根挂 `nosuid,noexec`；拦 `.`/`..` | `iso-run.v3.sh:77,140-141` | 放置 4755 文件后 capture 结果里无 s 位 |
| P2 | `nft -j list` 语义断言（含 catch-all reject 与 policy）替代 grep | `iso-run.v3.sh:68` | 手工删掉 reject 规则 → 必须 abort |
| P2 | 超时用 `start_new_session` + `killpg`（或 `pkill -u <uid>`） | `run_v5.py:63` | 造一个 `sleep 999` harness，超时后 `pgrep` 为空 |
| P2 | 日志/答案统一脱敏（不止 except 分支） | `run_v5.py:372,437` | 让 harness 回显 key，输出文件里必须只有 `sk-REDACTED` |
| P3 | `guard/README.md:18-19` 删掉不存在的 `setup-users.sh`/`setup-net.sh` 与 "uid 1001–1006" | `code/guard/README.md:18-19` | 全包 grep `1001-1006` 无结果 |
| P3 | `/etc/smem/arms.map` 显式 `install -m 0644 root:root`；iso-run 断言属主与模式 | `setup-arms.sh:30`；`iso-run.v3.sh:41` | `ls -l /etc/smem/arms.map` 为 root:root 644 |
| P3 | 断言 `$home` 在 `/home/arms/` 下再 `chown`/`rsync --delete` | `setup-arms.sh:51-53` | 把 map 的 home 改成 `/home/agent` → 必须 abort（否则 `--delete` 会清空共享 home） |
| P3 | 安装期校验已存在账号的 uid == map uid | `setup-arms.sh:45-48` | 预建一个 uid 5000 的同名账号 → 安装必须失败 |
| P3 | gid 冲突检查（现在只查 uid） | `setup-arms.sh:46` | 预占 61002 组 → 必须 abort |

---

## 14. 披露层面的具体修改建议

现有文本与代码/事实的偏差（都属"可直接改"的小改）：

| 位置 | 现文 | 问题 | 建议 |
|---|---|---|---|
| `README.md:391` | "装一张**持久**的 nftables 表" | 没有 `/etc/nftables.conf` 或 unit，重启即失效 | 改"安装一次（需持久化到 `/etc/nftables.conf`，当前未做）"，或补上持久化 |
| `README.md:391` | "规则只在安装期下发，运行期不碰，避免多臂并发互相抹规则" | 与代码一致 √ | 保留 |
| `README.md:390-391` | "v3 已实现并实测" | 实测只覆盖 id/cat/nc，未覆盖 HOME/KEY/PATH | 改为"已验证身份与端口矩阵；**尚未做过一次真实的 harness 调用**" |
| `README.md:323` | "harness 以 `agent` 运行" | 与 §7 的 v3 声明并列，读者无法判断当前行为 | 加"（v3 改为一臂一 uid，尚未启用）" |
| `README.md:325` | "`iso-run` 为每次 harness 调用创建独立 mount namespace + tmpfs" | 与 v3 `iso-run-v3` 混淆；v2 才是第二轮实际用的 | 写明版本 |
| `README.md:452` | `export SMEM_EVAL_ISO=/usr/local/bin/iso-run` | 引导复现者用 v1（共享 uid） | 改 `iso-run-v3` 并补 `SMEM_ARM_UIDS=1` + `setup-arms.sh` 步骤 |
| `README.md:306` | "执行器已加源头正则脱敏" | 只覆盖 except 分支 | 改"覆盖异常消息；正常 stdout/stderr 未脱敏"或补代码 |
| `code/guard/README.md:18-19` | `setup-users.sh`（uid 1001–1006）、`setup-net.sh` | 两个文件不存在；**1001–1006 正是 B1 的致命区间** | 删除两行 |
| `code/guard/README.md:47` | "`iso-run` 的 `--reuid=1001` 改成你的非特权用户 UID" | 对 v3 是错的引导（v3 不算术推导 uid） | 改为"v3 不从 uid 推导，改 `arms.map`" |
| `code/guard/README.md:54` | "`iso-run` 不隔离网络" | 对 v3 已不成立 | 限定为 v1/v2 |

---

## 15. 终审意见

**Request changes。**

- **可以 merge 的部分**：v3 的**设计**（臂名→uid、安装期一次性下发、交叉断言、保留 uid 拒绝、`(memstore)` 分级）值得保留，注释把踩过的坑记录得很清楚，这在同类包里少见。
- **不能 merge 的部分**：作为**可运行**的隔离层，v3 目前一个 harness 都跑不起来（HOME 死代码 + `/home/arms` 0700 + PASS_FILE 被 `/run` 遮蔽 + PATH 丢失），而它自己的 sudoers 又把刚建起来的 uid 边界重新打开（`(root) iso-run-v3` 任意参数）。默认路径仍是 v1 共享 uid，README 的复现指令也只给 v1。
- **最需要改变的认识**：这次评审里最危险的信号不是某一个 bug，而是**"实测通过"与"能跑"被同一句话覆盖**。三条负向测试（读不到 memstore、读不到别人 HOME、22 被拒）在**一个彻底坏掉的系统上同样全部通过**——因为 `/home/arms` 根本进不去。请把 §10 的 `--selftest` 加进去，让"验证"和"运行"走同一条代码路径；那一条改动会让上面 8 个 D 类差异全部变成启动期的硬失败。

如果时间只够做三件事：**(1) 修 HOME（P0-1）；(2) 删 `(root) iso-run-v3`（P0-2）；(3) 让 `rc=78` 能中止整个 run（P1-1）。** 做完这三件，v3 才第一次成为"能跑、且隔离边界不被自己拆掉"的东西。
