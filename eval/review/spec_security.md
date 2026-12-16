# 任务：以攻击者视角评审「SMem 记忆评测」的隔离设计

你的角色是**红队**。假设你要让「无记忆」对照组偷偷拿到答案，或让「有记忆」臂作弊。目标是找出评测隔离设计的漏洞。

## 待评审材料

目录：`$HOME/Documents/New project/smem-eval`

- `README.md` 第 4 节「评测链路审计」—— 已修复的泄漏通道清单
- `code/run_v5.py` —— 执行器，含以下防护：
  - `check_binding(cond)`：每题断言包装脚本绑定的 store 与本臂一致
  - `answers_on_disk()`：开跑前及每 25 题扫描 agent 可读路径是否含答案
  - `PRIVATE_TMP` / `/usr/local/bin/iso-run`：每题一个私有 tmpfs 的 /tmp
  - `seal_audit()`：每题封存工具调用转录
- `data/*.jsonl`、`data/answers.json`

## 已知的环境事实（远程评测机）

- 记忆库由独立用户 `memstore` 持有，权限 0700
- harness 以用户 `agent` 运行
- agent 唯一的记忆入口是 `/home/agent/bench/smem`，它 sudo 到 memstore 执行 `/usr/local/bin/smem-run`
- sudoers：`agent ALL=(memstore) NOPASSWD: /usr/local/bin/smem-run`
- 包装脚本内置命令白名单（只读）与路径穿越过滤，并硬编码 `SMEM_HOME`

## 必须逐项评估

1. **读取 `run_v5.py` 的防护代码**，找出逻辑漏洞：
   - `answers_on_disk()` 的检测词表规则（哪些答案会被跳过？会不会因为「不够独特」而漏检）
   - 扫描频率是每 25 题一次，中间的空窗期有多长，能否被利用
   - `check_binding()` 只校验包装脚本内容，能否被绕过
   - `seal_audit()` 在什么情况下会漏封存（已知 dsh 臂 0 封存）
2. **攻击面枚举**：agent 在题目运行期间能读写哪些位置？逐个列出，并判断能否用来跨题/跨臂传递信息（答案、笔记、结果文件）。
3. **私有 /tmp 的实际强度**：`iso-run` 用 `unshare --mount` + tmpfs + `setpriv` 降权。评估它是否真的隔离，还是存在逃逸/共享路径（例如 /dev/shm、/run、共享内存、环境变量传递、父进程可见性）。
4. **提示词层**：两臂提示词逐字相同，但都告诉 agent「笔记可通过 smem 获取」。评估这在空库臂上会造成什么行为偏差。
5. **审计日志的可信度**：如果 agent 能篡改或伪造转录，审计就失去意义。评估封存目录的权限与写入路径是否可被 agent 影响。
6. **残留风险**：即使所有已知通道都堵了，还有哪些「未知未知」（例如 harness 自身的缓存、网络回传、模型侧记忆）？

## 交付物

把结论写到 `$HOME/Documents/New project/smem-eval/review/security.md`，格式：

- 每个漏洞：**可利用性（高/中/低/理论）** + 具体利用路径 + 影响（会不会污染最终数字）+ 修复建议
- 明确区分「能实际拿到答案」与「只能干扰/拒绝服务」
- 最后一节：**在不改动现有数据的前提下，你对「无泄漏」这个声明打几分（0–100）？** 并说明扣分理由。

只读评审：不要修改 `smem-eval/` 下的数据文件与代码，只写 `review/security.md`。
