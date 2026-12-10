# 产物出处

每一个公布的数字都能追到这里：哪个脚本生成、读了哪些文件、那批文件的摘要。
摘要变了而产物没变，说明有数据没进生成流程；产物变了而摘要没变，说明脚本被人改过。

由 `code/gen_provenance.py` 生成，`verify.sh` 会重算并比对，手改无效。

| 产物 | 生成脚本 | 输入 | 文件数 | 输入摘要 | 产物摘要 |
|---|---|---|---|---|---|
| `stats.json` | `code/analyze.py` | `data/*.jsonl`、`data/agents/*.jsonl`、`data/questions.json`、`data/answers.json`、`data/repos.json` | 12 | `8ef4153c9c962d3a` | `1f8e82d43d7dbfb2` |
| `data/scale/stats.json` | `code/analyze_scale.py` | `data/scale/rep*`、`data/scale/*.jsonl`、`data/scale/questions.json` | 3 | `78711d6c376da4c4` | `859a0f6a828dadd3` |
| `data/real2/stats.json` | `code/analyze_real2.py` | `data/real2/rep*`、`data/real2/retry_out/`、`data/real2/questions.json`、`data/real2/answers.json` | 32 | `de6910a6b2dc40f8` | `d9168ac1681620c0` |
| `data/big/stats.json` | `code/analyze_real2.py` | `data/big/rep*`、`data/big/retry_out/`、`data/big/questions.json`、`data/big/answers.json` | 13 | `4d0c44b6cbef0f85` | `c41283c0d8aee546` |
| `data/shuf/stats.json` | `code/analyze_real2.py` | `data/shuf/rep*`、`data/shuf/retry_out/`、`data/shuf/questions.json`、`data/shuf/answers.json` | 21 | `da03c92cea8788c1` | `aa56a3902dd98305` |
| `data/real_x/stats.json` | `code/analyze_real2.py` | `data/real_x/rep*`、`data/real_x/retry_out/`、`data/real_x/questions.json`、`data/real_x/answers.json` | 39 | `fbff66c352dd8e8d` | `3ea9cc3561ed06fc` |
| `report.html` | `gen_report.py` | `stats.json`、`data/repos.json`、`data/answers.json` | 2 | `0192778105a1bda3` | `ec88d0984100e48f` |
| `data/model_pro/MANIFEST.sha256` | `code/analyze_model_pro.py` | `data/model_pro/*.jsonl`、`data/model_pro/ids.txt` | 4 | `834b820815388d12` | `e4410930c20597e7` |

## 两级复现

**一级：不要模型，只重算。** `./verify.sh` 从仓库内的原始记录重跑所有统计，
重生成报告，逐字节比对，并校验全部清单。它不需要联网、不需要密钥、不需要
仓库快照，几秒内跑完。任何人对任何一个数字有疑问，跑它即可。

**二级：真的重跑。** 需要 docker、一个 Anthropic 兼容网关和密钥。
`docs/reproduce.md` 给了完整命令。这一级复现的是方法，不一定复现出同样的
小数位——模型不是确定性的，服务端也会变。
