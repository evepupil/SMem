# 原始日志证据

这里收录评测机上的链路日志原件，供第三方核对那些无法从 jsonl 数据本身复算的声明。

| 文件 | 覆盖范围 | 用途 |
|---|---|---|
| `chain_interleaved.log` | block03–09 的完整日志 | 证明后七块的 `repo tree: clean`、每块的起止时间、无 ABORT |
| `chain_interleaved.log.abort_date` | block01–03（含被作废的那次） | block01/02 的 clean 记录在此 |
| `chain_interleaved.log.abort40` | block00–01（含作废） | block00 的唯一 clean 记录在此，**属作废轮次** |

## 能证明什么

- `grep -c "repo tree: clean"` 在有有效数据的两份日志中共 9 条，覆盖 block01–09
- 每块的起止时间戳与该轮结果文件的行数增量一致（该批数据归档在 `data/host_v1/interleaved/`）

## 不能证明什么

- **block00 没有留存的有效校验记录**：第一轮（`abort40`）里那条 clean 属作废数据，重启后 block00 被跳过
- 清单文件 `thin.sha256`（44,525 行）留在评测机，未随包发布，因此无法重算哈希
- 日志由链路脚本自己写出，agent 无法写入，但也因此属于**自述证据**而非独立审计
