# harness 配置（已脱敏）

三个 harness 在评测里怎么连模型，原样附上，只把密钥换成占位符。

| 文件 | 来源 | 作用 |
|---|---|---|
| `claude-settings.json` | `~/.claude/settings.json` | Claude Code 的环境与模型设置 |
| `codex-config.toml` | `~/.codex/config.toml` | Codex CLI 的 provider 与模型路由 |
| `dsh-cordis.patch.yml` | `~/.dsh/profiles/dsh-tui/cordis.patch.yml` | DSH 的自定义 API 渠道（叠加在 `headless` profile 上） |

## 脱敏方式

- `sk-` 开头的串 → `REDACTED_API_KEY`
- 32 位以上的十六进制串 → `REDACTED_HEX_TOKEN`
- 40 位以上的长串 → `REDACTED_LONG_TOKEN`

替换是机械的，未被替换的内容与线上一致。跑之前需要把占位符换回真实密钥，或用环境变量注入。

## 关键设置（这三个决定了实验是否可比）

```
三个 harness 的模型都是 deepseek-v4.1-flash
claude  → ANTHROPIC_BASE_URL 指向本地代理，/v1/messages
codex   → wire_api = "responses"，走本地 shim
dsh     → profile 取 headless，patch 取 dsh-tui 的 cordis.patch.yml
```

最后一条容易踩坑：直接用 `headless` 自己的 patch 会退回厂商路由，报
`no API key for provider deepseek-official`。必须用 `dsh-tui` 那份，因为只有它配了
自定义渠道。

## 注意

`codex-config.toml` 里的 `[features] code_mode_host = true` 是必须的。codex 0.172 把
shell 执行交给一个伴随二进制 `codex-code-mode-host`，缺了它 codex **无法执行任何命令**
——记忆臂会静默退化成"读不到笔记"，看起来像低分而不是故障。第一次容器跑就栽在这上面：
`codex_smem` 0/15，修好之后 15/15。
