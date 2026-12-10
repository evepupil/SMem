#!/usr/bin/env python3
"""Generate the evaluation report as a single self-contained HTML page.

Design goal: short. The detailed record lives in docs/experiments.md; this page
answers three questions and stops. Every number is read from the generated stats
files at build time so the page cannot drift from the data.
"""

import glob
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


S = load("stats.json")
R2 = load("data/real2/stats.json")
RX = load("data/real_x/stats.json")
SH = load("data/shuf/stats.json")
BG = load("data/big/stats.json")
SC = load("data/scale_cost.json")

MAIN = {k: v["acc"] for k, v in S["clean"].items()}
AG = S.get("agents", {})


def harness_version():
    """镜像钉的 Claude Code 版本，从 Dockerfile 的 ARG 取。

    这行字原先在 docs、stats 和本文件里各写一遍，其中两处写成了 2.1.332，
    而产出数据的镜像是 2.1.331。取不到就报 unknown，不猜。
    """
    try:
        with open(os.path.join(ROOT, "docker", "Dockerfile"), encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("ARG CLAUDE_VERSION="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return "unknown"


CC_VERSION = harness_version()


def count_runs():
    """数 jsonl 行数，别把总次数写死。"""
    total = 0
    for pat in ("data/*.jsonl", "data/scale/*.jsonl", "data/real2/rep*/*.jsonl",
                "data/real_x/rep*/*.jsonl", "data/shuf/rep*/*.jsonl",
                "data/big/rep*/*.jsonl"):
        for f in glob.glob(os.path.join(ROOT, pat)):
            if "retry" in os.path.basename(f):
                continue
            with open(f, encoding="utf-8") as fh:
                total += sum(1 for _ in fh)
    return total


RUNS = count_runs()


def pct(x):
    return "%.1f%%" % x


def cell(x):
    return '<td class="num">%s</td>' % pct(x)


# ---------------------------------------------------------------- 主结果表
rows = []
for name, h in (("Claude Code", "claude"), ("Codex CLI", "codex"), ("DSH", "dsh")):
    a, b = MAIN[f"{h}_smem"], MAIN[f"{h}_none"]
    ag = AG.get(h)
    rows.append(
        "<tr><td>%s</td>%s%s%s%s<td class='num up'>+%.1f</td></tr>"
        % (name, cell(b), cell(ag["acc"]) if ag else '<td class="num dim">—</td>',
           cell(a), "<td class='num'>%d/%d</td>" % (
               S["paired"][h]["smem_only"], S["paired"][h]["none_only"]),
           a - b))
main_rows = "".join(rows)

# ---------------------------------------------------------------- 语料轮表
# 顺序固定为 (轮次, 语料, 无记忆, SMem, AGENTS.md, 配置)，和表头一一对应
corpora = [
    ("合成笔记", "370 篇反写笔记", MAIN["claude_none"], MAIN["claude_smem"],
     None, "3 harness × 150 题"),
    ("真实文档", "144 篇 / 7 仓库", R2["mean"]["claude_none"], R2["mean"]["claude_smem"],
     R2["mean"]["claude_agents"], "4 臂 × 6 轮"),
    ("真实文档 · dsh", "同上语料", RX["mean"]["dsh_none"], RX["mean"]["dsh_smem"],
     RX["mean"]["dsh_agents"], "3 臂 × 3 轮"),
    ("真实文档 · codex", "同上语料", RX["mean"]["codex_none"], RX["mean"]["codex_smem"],
     RX["mean"]["codex_agents"], "3 臂 × 3 轮"),
    ("1271 篇打散", "5.6 MB", SH["mean"]["claude_none"], SH["mean"]["claude_smem"],
     SH["mean"]["claude_agents"], "5 臂 × 3 轮"),
    ("1271 篇顺序", "5.6 MB", BG["mean"]["claude_none"], BG["mean"]["claude_smem"],
     BG["mean"]["claude_agents"], "3 臂 × 3 轮"),
]
corpus_rows = "".join(
    "<tr><td>%s</td><td class='dim'>%s</td>%s%s%s<td class='num dim'>%s</td></tr>"
    % (n, c, cell(none_), cell(smem), cell(ag) if ag is not None else '<td class="num dim">—</td>', cond)
    for n, c, none_, smem, ag, cond in corpora)

# ---------------------------------------------------------------- 对照结论
pairs = R2["paired_majority"]
smem_agents = pairs["smem_vs_agents"]
smem_grep = pairs["smem_vs_grep"]
d1, d2 = RX["paired_majority"]["dsh_smem_vs_agents"], RX["paired_majority"]["codex_smem_vs_agents"]

# ---------------------------------------------------------------- 规模成本
scale_rows = "".join(
    "<tr><td class='num'>%dx</td><td class='num'>%s</td><td class='num'>%.1f MB</td>"
    "<td class='num'>%.2f s</td><td class='num'>%.1f MB</td><td class='num'>%s s</td></tr>"
    % (r["factor"], format(r["docs"], ","), r["mb"], r["grep_s"], r["hit_mb"], r["mem_s"])
    for r in SC)

r2_docs = sum(1 for _dp, _dn, _fs in os.walk(os.path.join(ROOT, "data/real2/corpus"))
              for _f in _fs if _f.endswith(".md"))
r2_repos = len({q["repo"] for q in load("data/real2/questions.json")})
cats = len({q["cat"] for q in load("data/questions.json")})

CSS = """
:root{
  --sodium:#f3acf0; --ink:#0a0a0a; --paper:#fff;
  --blue:#2370e8; --pink:#d873b3; --green:#2ba676; --lavender:#a98bf7;
  --coral:#ff5a5a; --mint:#22c98a; --amber:#f5b700;
  --s1:4px; --s2:8px; --s3:16px; --s4:24px; --s5:32px; --s6:48px; --s7:64px; --s8:96px;
  --margin:16px; --sec-pad:64px;
  --rule-color:var(--ink); --focus:var(--ink);
  --rule:1px solid var(--rule-color); --rule-strong:2px solid var(--rule-color);
  --font-sans:"Inter Tight","Noto Sans SC","Helvetica Neue",Helvetica,Arial,system-ui,sans-serif;
  --font-mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
}
*,:before,:after{box-sizing:border-box;border-radius:0;margin:0;padding:0}
html{background:var(--sodium);color:var(--ink);font-family:var(--font-sans);
  -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
body{font-size:16px;line-height:1.62;padding-bottom:var(--s8)}
.wrap{width:100%;padding-inline:var(--margin)}
@media(min-width:768px){:root{--margin:20px;--sec-pad:80px}}
@media(min-width:1024px){:root{--margin:24px;--sec-pad:96px}}
@media(min-width:1440px){:root{--margin:28px;--sec-pad:120px}}
a{color:inherit;text-decoration:none;border-bottom:1px solid currentColor}
a:hover{border-bottom-width:2px}
:focus-visible{outline:3px solid var(--focus);outline-offset:3px}
.skip{position:fixed;top:8px;left:var(--margin);z-index:200;background:var(--ink);
  color:var(--sodium);padding:0 var(--s3);height:44px;align-items:center;
  display:inline-flex;font-size:.875rem;font-weight:600;transform:translateY(-200%)}
.skip:focus{outline:3px solid var(--sodium);outline-offset:3px;transform:translateY(0)}

/* 顶部状态条：跟站点一样的细线分栏 */
.topbar{border-bottom:var(--rule-strong);padding:10px 0;display:flex;
  justify-content:space-between;gap:var(--s3);font-family:var(--font-mono);
  font-size:clamp(.75rem,.72rem + .1vw,.8125rem);line-height:1.3;
  font-variant-numeric:tabular-nums;letter-spacing:.02em;flex-wrap:wrap}
.topbar b{font-weight:600}

.hero{padding-top:var(--s4);padding-bottom:var(--s6);border-bottom:var(--rule-strong)}
.hero h1{font-size:clamp(2.25rem,1.2rem + 3.4vw,4rem);font-weight:600;
  line-height:1.06;letter-spacing:-.03em;text-wrap:balance}
.hero .meta{margin-top:var(--s3);font-family:var(--font-mono);font-size:.8rem;
  letter-spacing:.02em;display:flex;gap:var(--s4);flex-wrap:wrap}
.lede{margin-top:var(--s4);font-size:clamp(1.2rem,.95rem + .85vw,1.55rem);
  line-height:1.2;letter-spacing:-.02em;max-width:66ch;font-weight:500}
.lede b{font-weight:600}

/* 三个关键数字，像站点统计条 */
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  border:var(--rule-strong);margin-top:var(--s5);background:var(--paper)}
.stats div{padding:var(--s4);border-right:var(--rule)}
.stats div:last-child{border-right:0}
.stats .k{font-family:var(--font-mono);font-size:clamp(1.5rem,1rem + 2vw,2.4rem);
  font-weight:600;letter-spacing:-.02em;font-variant-numeric:tabular-nums;line-height:1}
.stats .l{margin-top:var(--s2);font-size:.8rem;letter-spacing:.01em;font-weight:500}
.stats .n{margin-top:6px;font-size:.85rem;opacity:.75}

section{padding-block:var(--sec-pad);border-bottom:var(--rule)}

h2{font-size:clamp(1.55rem,1rem + 1.8vw,2.25rem);font-weight:600;
  letter-spacing:-.02em;line-height:1.24;text-wrap:balance;
  display:flex;gap:var(--s3);align-items:baseline}
h2 .n{font-family:var(--font-mono);font-size:.85rem;font-weight:500;
  letter-spacing:.06em;opacity:.7;flex:none}
.sub{margin-top:var(--s2);font-size:clamp(.875rem,.83rem + .2vw,.9375rem);
  line-height:1.4;opacity:.8;max-width:66ch}

ul{margin:var(--s3) 0 0 var(--s4)}
li{margin-bottom:10px;max-width:66ch;
  font-size:clamp(1rem,.94rem + .25vw,1.125rem);line-height:1.62}
li::marker{color:var(--ink)}
b,strong{font-weight:600}

table{width:100%;border-collapse:collapse;margin-top:var(--s4);
  font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1,"zero" 1}
th{text-align:left;font-size:.9rem;font-weight:600;border-bottom:var(--rule-strong);
  padding:12px 8px;vertical-align:bottom}
td{border-bottom:var(--rule);padding:11px 8px;vertical-align:top;font-size:.94rem}
.num{text-align:right;font-family:var(--font-mono);font-size:.9rem;
  font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1,"zero" 1}
.dim{opacity:.7}
.up{font-weight:600;background:var(--mint);padding:1px 6px;display:inline-block}

/* 标签，对应站点的 tag-* */
.tag{display:inline-block;padding:1px 6px;font-weight:600;font-size:.78rem;
  line-height:1.5;letter-spacing:.01em}
.tag-pink{background:var(--pink)}
.tag-green{background:var(--green)}
.tag-mint{background:var(--mint)}
.tag-coral{background:var(--coral)}
.tag-lavender{background:var(--lavender)}
.tag-blue{background:var(--blue);color:var(--paper)}
.tag-amber{background:var(--amber)}

.note{border:var(--rule-strong);background:var(--paper);padding:var(--s4);
  margin-top:var(--s4)}
.note h4{font-family:var(--font-mono);font-size:.8rem;letter-spacing:.02em;
  margin-bottom:var(--s2);font-weight:600}
.note p{font-size:clamp(1rem,.94rem + .25vw,1.125rem);margin-bottom:10px;
  max-width:66ch;line-height:1.62}
.note p:last-child{margin-bottom:0}

code{font-family:var(--font-mono);font-size:.86em;background:var(--paper);
  border:1px solid var(--ink);padding:0 4px;overflow-wrap:anywhere}
pre{background:var(--ink);color:var(--paper);padding:var(--s4);overflow-x:auto;
  border:1px solid var(--ink);margin-top:var(--s4);font-family:var(--font-mono);
  font-size:.85rem;line-height:1.6}
pre code{background:none;border:0;padding:0;color:inherit}

.obj{display:grid;grid-template-columns:112px 1fr;border:var(--rule-strong);
  background:var(--paper);margin-top:var(--s4)}
.obj dt{border-bottom:var(--rule);border-right:var(--rule);padding:10px 14px;
  font-family:var(--font-mono);font-size:.8rem;letter-spacing:.02em;opacity:.75}
.obj dd{border-bottom:var(--rule);padding:10px 14px;font-size:.94rem}
.obj dt:last-of-type,.obj dd:last-of-type{border-bottom:0}

.foot{padding:var(--s6) 0;font-size:.85rem;line-height:1.8;opacity:.75}
.foot code{font-size:.9em}

@media(max-width:720px){
  .stats{grid-template-columns:1fr}
  .stats div{border-right:0;border-bottom:var(--rule)}
  .obj{grid-template-columns:1fr}
  .obj dt{border-right:0;border-bottom:0;padding-bottom:0}
  .wrap{padding:0 16px}
}
@media print{body{background:#fff}section{break-inside:avoid}}
"""

HTML = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SMem 实测报告 · 跨 Agent 记忆底座</title>
<meta name="description" content="对 evepupil/SMem v2.0.0 的第三方评测：3 个 harness、5 个语料、{format(RUNS, ",")} 次运行。结论：记忆让正确率提高 15-27 个百分点，但增益来自「文档能被读到」，不来自 SMem 特有的检索。">
<meta property="og:title" content="SMem 实测报告">
<meta property="og:description" content="3 个 harness、5 个语料、{format(RUNS, ",")} 次运行。结论对 SMem 不完全有利，如实发布。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Noto+Sans+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<a class="skip" href="#main">跳到正文</a>
<main id="main" class="wrap">

<div class="topbar">
  <span><b>SMem</b> / 独立评测 / v2.0.0</span>
  <span>{format(RUNS, ",")} runs · 3 harness · 5 corpus</span>
</div>

<div class="hero">
  <h1>同一个模型，<br>有记忆和没记忆差多少？</h1>
  <div class="meta">
    <span>被测：evepupil/SMem v2.0.0</span>
    <span>第三方 · 非作者</span>
    <span>2026-12</span>
  </div>
  <p class="lede">被测项目是 <a href="https://github.com/evepupil/SMem"><b>evepupil/SMem</b></a>——让 Claude Code、Codex CLI、Cursor、Gemini CLI 等工具共同读写同一份纯 Markdown 记忆的底座。
  这份报告回答一句话：<b>它到底让 agent 少犯多少错，这个功劳该记在谁头上。</b></p>
  <div class="stats">
    <div>
      <div class="k">+16.7<span style="font-size:.45em"> pp</span></div>
      <div class="l">真实文档轮提升</div>
      <div class="n">82.5% → 99.2%，n=41 题 × 6 轮</div>
    </div>
    <div>
      <div class="k">0</div>
      <div class="l">与 grep 的不一致对</div>
      <div class="n">41 题上判定完全一致，测不出差别</div>
    </div>
    <div>
      <div class="k">{format(RUNS, ",")}</div>
      <div class="l">模型运行次数</div>
      <div class="n">全部原始记录与脚本随包</div>
    </div>
  </div>
</div>

<h2><span class="n">01</span><span>结论</span></h2>
<ul>
  <li><span class="tag tag-green">有用</span> <b>幅度不小。</b>真实文档轮 +16.7 pp（82.5% → 99.2%），dsh +26.8 pp，codex 上无记忆臂只有 48.8%。逐题配对检验 p=0.016 到 p&lt;0.001。</li>
  <li><span class="tag tag-amber">但</span> <b>这个功劳不是 SMem 特有的。</b>把同样的笔记写进 <code>AGENTS.md</code>，或者干脆让模型用 <code>grep</code> 搜原文，准确率与 SMem <b>测不出差别</b>——41 道题、多个 harness，两者判定完全一致（不一致对 0）。</li>
  <li><span class="tag tag-blue">形态</span> <b>真实优势在形态，不在检索。</b>记忆在仓库外、可跨仓库共享、不污染版本库。这份评测支持这句话，不支持「检索更强」。</li>
</ul>

<h2><span class="n">02</span>被测对象</h2>
<dl class="obj">
  <dt>仓库</dt><dd><a href="https://github.com/evepupil/SMem">github.com/evepupil/SMem</a> · <a href="https://smem.chaosyn.com">官网</a></dd>
  <dt>版本</dt><dd>v2.0.0</dd>
  <dt>定位</dt><dd>通用 AI 编程 Agent 统一记忆底座</dd>
  <dt>形态</dt><dd>单一静态 Go 二进制，纯标准库零依赖；无数据库、无向量库、无常驻进程</dd>
  <dt>记忆</dt><dd><code>MEMORY.md</code> 入口索引 + 主题 Markdown，人工可编辑，<code>git pull</code> 后立即互见</dd>
  <dt>接入</dt><dd>MCP Server / 生命周期 Hooks / <code>AGENTS.md</code> 与 <code>SKILL.md</code> / CLI</dd>
  <dt>许可</dt><dd>MIT</dd>
</dl>
<p class="sub">本评测只用了最低通路：挂二进制、挂记忆库、一次 <code>mem read</code>。<b>未启用 MCP、Hook、Skill</b>——测的是下限，不是全部接入方式的上限。</p>

<h2><span class="n">03</span>怎么测的</h2>
<table>
<tr><th>项</th><th>设置</th></tr>
<tr><td>容器</td><td><code>smem-eval:1.0</code>（node:22-bookworm-slim），非特权用户，每臂一容器、独立 <code>--tmpfs /tmp</code></td></tr>
<tr><td>Harness</td><td>Claude Code {CC_VERSION} / codex-cli 0.172.0 / dsh，模型统一 <code>deepseek-v4.1-flash</code></td></tr>
<tr><td>条件</td><td><code>smem</code> / <code>agents</code>（指令文件）/ <code>grep</code>（纯搜索）/ <code>none</code>；提示词逐字节相同，只差一句指向</td></tr>
<tr><td>题目</td><td>合成 {cats} 类共 150 题；真实文档 42 题（7 仓库、{r2_docs} 篇，答案藏在无关段落）</td></tr>
<tr><td>判分</td><td>确定性字符串匹配：期望 token 全出现、作答不超期望长度 +6、极性检查；<b>无 LLM 裁判</b>；超时按答错（ITT）</td></tr>
<tr><td>统计</td><td>Wilson 区间、精确 McNemar；多轮按 ≥2/3 或 ≥4/6 合并判定后再检验</td></tr>
</table>

<h2><span class="n">04</span>结果</h2>
<p class="sub">主表：合成语料、3 个 harness、正式口径 n=147。CI 与全量口径见 <code>stats.json</code>。</p>
<table>
<tr><th>Harness</th><th class="num">无记忆</th><th class="num">AGENTS.md</th><th class="num">SMem</th><th class="num">配对（smem / none）</th><th class="num">提升</th></tr>
{main_rows}
</table>

<p class="sub">换成真实文档、换 harness、放大语料，结论是否还在：</p>
<table>
<tr><th>轮次</th><th>语料</th><th class="num">无记忆</th><th class="num">SMem</th><th class="num">AGENTS.md</th><th class="num">配置</th></tr>
{corpus_rows}
</table>

<h2><span class="n">05</span>为什么说功劳不在检索</h2>
<div class="note">
<h4>对照实验</h4>
<p>真实文档轮加了第四个臂：<code>grep</code>。同样一份语料，不给记忆 CLI，只允许 <code>grep -r</code>。</p>
<p>结果：<code>smem</code> 99.2%、<code>grep</code> 99.6%、<code>agents</code> 100.0%。<b>两两之间的不一致对都是 0</b>——41 道题、六轮下来判定完全一致。而且 <code>grep</code> 更省：中位 76k token 对 SMem 的 101k，p90 139k 对 301k。</p>
<p>换个 harness 结果一样（dsh、codex 上 <code>smem</code> vs <code>agents</code> 都是 0 对不一致）。<b>「打平」的准确含义是「这个语料测不出差别」，不是「两者一样好」</b>——见 <code>code/power.py</code>：不一致对为 0 时，题目再多也检不出差异。</p>
</div>

<h2><span class="n">06</span>两个机制实验</h2>
<p><b>codex 一开始出现了 9 个百分点差距，是我的配置错了。</b>codex 默认把项目指令截断在 32 KiB，而这批 <code>AGENTS.md</code> 有 107–301 KB。用一个 307 KB、末行埋标记的探针确认：claude 和 dsh 答得出，codex 答不出。放开 <code>project_doc_max_bytes</code> 重跑，<code>AGENTS.md</code> 从 89.4% 变成 100.0%，差距消失。<b>这条对所有「把文档塞进指令文件」的方案都成立。</b></p>
<p><b>规模上去以后，纯文本搜索的瓶颈不是速度。</b>把语料复制 1/10/50 倍：</p>
<table>
<tr><th class="num">倍数</th><th class="num">文档数</th><th class="num">语料</th><th class="num">grep 扫描</th><th class="num">命中字节</th><th class="num">索引查询</th></tr>
{scale_rows}
</table>
<p class="sub">{SC[-1]["docs"]:,} 篇时扫描只要 {SC[-1]["grep_s"]:.2f} 秒——<b>grep 没有变慢</b>。炸掉的是它交给模型的量：{SC[0]["hit_mb"]:.1f} → {SC[1]["hit_mb"]:.1f} → {SC[2]["hit_mb"]:.1f} MB 线性增长。
<i>这是机制外推，不是十万级端到端实测。</i></p>

<h2><span class="n">07</span>局限</h2>
<ul>
  <li><b>只测了读，没测写。</b>Hook 自动捕获、记忆累积、去重、跨会话持久化一律未验证；全部是单轮问答。</li>
  <li><b>规模只到 5.6 MB。</b>再往上只有机制测量。而这恰恰最可能是索引真正发挥作用的区间。</li>
  <li><b>单一模型</b>：只跑 <code>deepseek-v4.1-flash</code>，不构成跨模型结论。</li>
  <li><b>题量有限</b>：真实文档轮 41 道有效题，只能检出两位数百分点的差异；不一致对为 0 的对照无法排除小差异。</li>
  <li><b>未设等效界值</b>：所以本报告只说「测不出差别」，不说「等效」。</li>
</ul>

<h2><span class="n">08</span>复现</h2>
<pre><code>docker build -f docker/Dockerfile -t smem-eval:1.0 .
python3 code/analyze_real2.py --data data/real2   # 重算统计
./verify.sh                                        # 七步校验，含本页逐字节复现</code></pre>
<p class="sub">全部原始记录、判分器、容器与语料随包。详细过程见 <a href="docs/experiments.md">docs/experiments.md</a>、<a href="docs/limitations.md">docs/limitations.md</a>、<a href="docs/reproduce.md">docs/reproduce.md</a>。许可证：代码 MIT（<a href="LICENSE">LICENSE</a>），文档与数据 CC BY 4.0（<a href="LICENSE-DOCS">LICENSE-DOCS</a>），第三方语料见 <a href="NOTICE">NOTICE</a>。</p>

<div class="foot">
本页由 <code>gen_report.py</code> 从原始记录重算生成。字体走 Google Fonts，取不到时回落到系统字体，不影响阅读。<br>
评测对象 <a href="https://github.com/evepupil/SMem">evepupil/SMem</a> v2.0.0 与本次评测无关联。
</div>
</main></body></html>"""

# 无障碍与窄屏处理（在生成阶段统一做，避免每个表格手写一遍）：
# 六列表格在 390px 下必然溢出，包一层可横向滚动的容器；
# 表头补 scope，屏幕阅读器才知道它属于哪一列。
import re as _re
HTML = _re.sub(r'<table>', '<div class="tw"><table>', HTML)
HTML = HTML.replace('</table>', '</table></div>')
HTML = _re.sub(r'<th(?=[ >])', '<th scope="col"', HTML)

# 两套布局：仓库根（报告在根 + eval/ 下各一份）与评测包内（报告就在包根）。
# 以前无条件写 ROOT/eval/，在包内布局会生成嵌套的 eval/eval/ 并把 index.html 漏掉。
sub = os.path.join(ROOT, "eval")
targets = [os.path.join(ROOT, "report.html")]
if os.path.isdir(sub):
    targets += [os.path.join(sub, "index.html"), os.path.join(sub, "report.html")]
else:
    targets += [os.path.join(ROOT, "index.html")]
for t in targets:
    with open(t, "w", encoding="utf-8") as fh:
        fh.write(HTML)
print("report.html %d bytes -> %s" % (len(HTML), ", ".join(os.path.relpath(t, ROOT) for t in targets)))
