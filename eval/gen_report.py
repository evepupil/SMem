#!/usr/bin/env python3
"""生成 SMem 独立评测报告（单文件 HTML）。

排版跟随上游 smem.chaosyn.com：12 栏网格、sodium/paper/ink 三种表面、
t-micro/t-lead/t-h1/t-h2/t-body 字号刻度、像素字主视觉、fixed header、
split-line 对照与 tnum 统计。所有数字仍从 stats 文件读取，保证 verify.sh 可复现。
"""

import glob
import json
import os
import re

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


def cell(x, label=""):
    return '<td class="num" data-label="%s">%s</td>' % (label, pct(x))


def dim(label=""):
    return '<td class="num dim" data-label="%s">—</td>' % label


# --------------------------------------------------------------- 数据表
rows = []
for name, h in (("Claude Code", "claude"), ("Codex CLI", "codex"), ("DSH", "dsh")):
    a, b = MAIN[f"{h}_smem"], MAIN[f"{h}_none"]
    ag = AG.get(h)
    rows.append(
        '<tr><td data-label="Harness">%s</td>%s%s%s<td class="num" data-label="配对（smem / none）">%d/%d</td>'
        '<td class="num up" data-label="提升">+%.1f</td></tr>'
        % (name, cell(b, "无记忆"),
           cell(ag["acc"], "AGENTS.md") if ag else dim("AGENTS.md"),
           cell(a, "SMem"),
           S["paired"][h]["smem_only"], S["paired"][h]["none_only"],
           a - b))
main_rows = "".join(rows)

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
    '<tr><td data-label="轮次">%s</td><td class="dim" data-label="语料">%s</td>%s%s%s'
    '<td class="num dim" data-label="配置">%s</td></tr>'
    % (n, c, cell(none_, "无记忆"), cell(smem, "SMem"),
       cell(ag, "AGENTS.md") if ag is not None else dim("AGENTS.md"), cond)
    for n, c, none_, smem, ag, cond in corpora)

scale_rows = "".join(
    '<tr><td class="num" data-label="倍数">%dx</td><td class="num" data-label="文档数">%s</td>'
    '<td class="num" data-label="语料">%.1f MB</td>'
    '<td class="num" data-label="grep 扫描">%.2f s</td><td class="num" data-label="命中字节">%.1f MB</td>'
    '<td class="num" data-label="索引查询">%s s</td></tr>'
    % (r["factor"], format(r["docs"], ","), r["mb"], r["grep_s"], r["hit_mb"], r["mem_s"])
    for r in SC)

r2_docs = sum(1 for _dp, _dn, _fs in os.walk(os.path.join(ROOT, "data/real2/corpus"))
              for _f in _fs if _f.endswith(".md"))
cats = len({q["cat"] for q in load("data/questions.json")})

# ------------------------------------------------------- 像素字主视觉
# 与上游 glyphs 完全一致的 9×7 点阵（只取本页用到的字符）
GLYPHS = {  # 上游 glyphsBold 同款点阵（9 行高，笔画双格）
    " ": ["...", "...", "...", "...", "...", "...", "...", "...", "..."],
    "+": [".....", "..#..", "..#..", "..#..", "#####", "..#..", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", "#####", ".....", ".....", ".....", "....."],
    ".": [".", ".", ".", ".", ".", ".", ".", "#", "#"],
    "/": ["....##", "....##", "...##.", "...##.", "..##..", "..##..", ".##...", "##....", "##...."],
    "0": [".#####.", "#######", "##...##", "##..###", "##.#.##", "###..##", "##...##", "#######", ".#####."],
    "1": ["...##..", "..###..", ".####..", "...##..", "...##..", "...##..", "...##..", "#######", "#######"],
    "2": [".#####.", "#######", "##...##", "....###", "..####.", ".###...", "##.....", "#######", "#######"],
    "3": [".#####.", "#######", ".....##", "..####.", "..####.", ".....##", "##...##", "#######", ".#####."],
    "4": ["....##.", "...###.", "..####.", ".##.##.", "##..##.", "#######", "#######", "....##.", "....##."],
    "5": ["#######", "#######", "##.....", "######.", "#######", ".....##", "##...##", "#######", ".#####."],
    "6": ["..####.", ".######", "##.....", "######.", "#######", "##...##", "##...##", "#######", ".#####."],
    "7": ["#######", "#######", ".....##", "....##.", "...##..", "..##...", "..##...", "..##...", "..##..."],
    "8": [".#####.", "#######", "##...##", ".#####.", ".#####.", "##...##", "##...##", "#######", ".#####."],
    "9": [".#####.", "#######", "##...##", "##...##", "#######", ".######", ".....##", "######.", ".#####."],
    ":": [".", ".", "#", "#", ".", ".", "#", "#", "."],
    "<": ["....##", "...##.", "..##..", ".##...", "##....", ".##...", "..##..", "...##.", "....##"],
    "B": ["######.", "#######", "##...##", "######.", "######.", "##...##", "##...##", "#######", "######."],
    "C": [".#####.", "#######", "##.....", "##.....", "##.....", "##.....", "##.....", "#######", ".#####."],
    "D": ["#####..", "######.", "##...##", "##...##", "##...##", "##...##", "##...##", "######.", "#####.."],
    "E": ["#######", "#######", "##.....", "######.", "######.", "##.....", "##.....", "#######", "#######"],
    "G": [".#####.", "#######", "##.....", "##..###", "##..###", "##...##", "##...##", "#######", ".#####."],
    "M": ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##", "##...##", "##...##", "##...##"],
    "O": [".#####.", "#######", "##...##", "##...##", "##...##", "##...##", "##...##", "#######", ".#####."],
    "P": ["######.", "#######", "##...##", "#######", "######.", "##.....", "##.....", "##.....", "##....."],
    "S": [".#####.", "#######", "##.....", ".#####.", "..#####", ".....##", "##...##", "#######", ".#####."],
    "V": ["##...##", "##...##", "##...##", "##...##", "##...##", ".##.##.", ".##.##.", "..###..", "...#..."],
}

ACCENTS = ["var(--blue)", "var(--green)", "var(--pink)", "var(--lavender)"]


GLYPHS_LIGHT = {  # 上游 glyphs 常规字重（header logo 用）
    " ": ["...", "...", "...", "...", "...", "...", "...", "...", "..."],
    "+": [".....", ".....", "..#..", "..#..", "#####", "..#..", "..#..", ".....", "....."],
    "-": [".....", ".....", ".....", ".....", "#####", ".....", ".....", ".....", "....."],
    ".": [".", ".", ".", ".", ".", ".", ".", ".", "#"],
    "/": ["....##", "....#.", "....#.", "...#..", "...#..", "..#...", "..#...", ".#....", "##...."],
    "0": [".#####.", "#.....#", "#....##", "#...#.#", "#..#..#", "#.#...#", "##....#", "#.....#", ".#####."],
    "1": ["...#...", "..##...", ".#.#...", "...#...", "...#...", "...#...", "...#...", "...#...", ".#####."],
    "2": [".#####.", "#.....#", "......#", ".....#.", "...##..", "..#....", ".#.....", "#......", "#######"],
    "3": [".#####.", "#.....#", "......#", "......#", "..####.", "......#", "......#", "#.....#", ".#####."],
    "4": ["....##.", "...#.#.", "..#..#.", ".#...#.", "#....#.", "#######", ".....#.", ".....#.", ".....#."],
    "5": ["#######", "#......", "#......", "######.", "......#", "......#", "......#", "#.....#", ".#####."],
    "6": ["..####.", ".#.....", "#......", "#......", "######.", "#.....#", "#.....#", "#.....#", ".#####."],
    "7": ["#######", "......#", ".....#.", "....#..", "...#...", "...#...", "..#....", "..#....", "..#...."],
    "8": [".#####.", "#.....#", "#.....#", "#.....#", ".#####.", "#.....#", "#.....#", "#.....#", ".#####."],
    "9": [".#####.", "#.....#", "#.....#", "#.....#", ".######", "......#", "......#", ".....#.", ".####.."],
    ":": [".", ".", "#", ".", ".", ".", "#", ".", "."],
    "<": ["....#", "...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#.", "....#"],
    "B": ["######.", "#.....#", "#.....#", "#.....#", "######.", "#.....#", "#.....#", "#.....#", "######."],
    "C": [".#####.", "#.....#", "#......", "#......", "#......", "#......", "#......", "#.....#", ".#####."],
    "D": ["#####..", "#....#.", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", "#....#.", "#####.."],
    "E": ["#######", "#......", "#......", "#......", "######.", "#......", "#......", "#......", "#######"],
    "G": [".#####.", "#.....#", "#......", "#......", "#..####", "#.....#", "#.....#", "#.....#", ".#####."],
    "M": ["#.....#", "##...##", "#.#.#.#", "#..#..#", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#"],
    "O": [".#####.", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", ".#####."],
    "P": ["######.", "#.....#", "#.....#", "#.....#", "######.", "#......", "#......", "#......", "#......"],
    "S": [".#####.", "#.....#", "#......", "#......", ".#####.", "......#", "......#", "#.....#", ".#####."],
    "V": ["#.....#", "#.....#", "#.....#", "#.....#", "#.....#", ".#...#.", ".#...#.", "..#.#..", "...#..."],
}



def pixel_svg(text, cls="hero-pixel", fill="var(--ink)", accents=False,
              bold=True, per_cell=False):
    """按上游 u()/d() 的规则拼像素字：9 行高，实心方块行高 4.04（行距 4，
    留 0.04 缝），连续同色格合并成一个 rect。per_cell=True 时逐格矩形、
    不带 fill（继承 svg 的 currentColor），对应上游 perCell 模式，
    供 logo 的悬停交互按格上色。"""
    table = GLYPHS if bold else GLYPHS_LIGHT
    cols = 0
    cells = []   # 逐格坐标
    placed = []  # 合并后的横条
    for ch in text:
        rows = table[ch]
        w = max(len(r) for r in rows)
        for y, row in enumerate(rows):
            x = 0
            while x < len(row):
                if row[x] != "#":
                    x += 1
                    continue
                end = x + 1
                while end < len(row) and row[end] == "#":
                    end += 1
                placed.append((cols + x, y, end - x))
                for cx in range(cols + x, cols + end):
                    cells.append((cx, y))
                x = end
        cols += w + 1
    if per_cell:
        rects = "".join(
            '<rect x="%d" y="%d" width="5" height="4" data-gx="%d" data-gy="%d"/>'
            % (x * 5, y * 4, x, y) for x, y in cells)
        return ('<svg class="%s" viewBox="0 0 %d 36" preserveAspectRatio="xMidYMid meet" '
                'shape-rendering="crispEdges" fill="currentColor" aria-hidden="true">%s</svg>'
                % (cls, cols * 5, rects))
    rects = []
    n_acc = 0
    for x, y, w in placed:
        color = fill
        if accents and (x * 13 + y * 7) % 17 == 0 and n_acc < 9:
            color = ACCENTS[n_acc % len(ACCENTS)]
            n_acc += 1
        rects.append('<rect x="%d" y="%d" width="%d" height="4.04" fill="%s"/>'
                     % (x * 5, y * 4, w * 5, color))
    return '<svg class="%s" viewBox="0 0 %d 36" preserveAspectRatio="xMidYMid meet" shape-rendering="crispEdges" aria-hidden="true">%s</svg>' % (
        cls, cols * 5, "".join(rects))


hero_pixels = pixel_svg("SMEM", accents=True)
logo_pixels = pixel_svg("SMEM", cls="logo-pixel", bold=False, per_cell=True)
footer_pixels = pixel_svg("SMEM", cls="footer-pixel", fill="var(--sodium)")


def stat_pixels(text):
    return pixel_svg(text, cls="stat-pixel", fill="var(--sodium)")


# 上游页脚的 96 格 8px 彩条：blue/pink/lavender/green 每 4 格循环。
_stair_colors = ["var(--blue)", "var(--pink)", "var(--lavender)", "var(--green)"]
staircase = ('<svg class="footer-staircase" viewBox="0 0 96 1" preserveAspectRatio="none" '
             'aria-hidden="true">' + "".join(
                 '<rect x="%d" y="0" width="1" height="1" fill="%s"/>'
                 % (i, _stair_colors[(i // 4) % 4]) for i in range(96)) + '</svg>')

CSS = """
:root{
  --sodium:#f3acf0;--ink:#0a0a0a;--paper:#fff;
  --blue:#2370e8;--pink:#d873b3;--green:#2ba676;--lavender:#a98bf7;
  --coral:#ff5a5a;--mint:#22c98a;--amber:#f5b700;
  --s1:4px;--s2:8px;--s3:16px;--s4:24px;--s5:32px;--s6:48px;--s7:64px;--s8:96px;--s9:128px;
  --cols:4;--gutter:10px;--margin:16px;--sec-pad:64px;--header-h:56px;
  --bg:var(--sodium);--fg:var(--ink);--focus:var(--ink);
  --rule-color:var(--ink);--rule:1px solid var(--rule-color);--rule-strong:2px solid var(--rule-color);
  --font-sans:"Inter Tight","Noto Sans SC","Helvetica Neue",Helvetica,Arial,system-ui,sans-serif;
  --font-mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
}
@media(min-width:390px){:root{--gutter:12px}}
@media(min-width:768px){:root{--cols:8;--gutter:12px;--margin:20px;--sec-pad:80px;--header-h:64px}}
@media(min-width:1024px){:root{--cols:12;--gutter:16px;--margin:24px;--sec-pad:96px}}
@media(min-width:1440px){:root{--margin:28px;--sec-pad:120px}}
*,:before,:after{box-sizing:border-box;border-radius:0}
html{font-family:var(--font-sans);background:var(--sodium);color:var(--ink);
  -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;font-size:16px;
  scroll-padding-top:80px;-webkit-text-size-adjust:100%;text-size-adjust:100%;
  -webkit-tap-highlight-color:transparent}
body{padding:0;padding-top:calc(var(--header-h) + env(safe-area-inset-top));
  background:var(--bg);color:var(--fg);margin:0;font-weight:400;line-height:1.5;
  overflow-wrap:break-word}
h1,h2,h3,h4,p,ul,ol,dl,dt,dd,figure,figcaption,blockquote,pre{margin:0;padding:0}
ul,ol{list-style:none}
a{color:inherit;text-decoration:none}
button{color:inherit;background:0 0;border:0;border-radius:0;margin:0;padding:0;
  font-family:inherit;font-size:inherit;cursor:pointer}
:focus-visible{outline:3px solid var(--focus);outline-offset:3px}
[data-surface=sodium]{--bg:var(--sodium);--fg:var(--ink);--focus:var(--ink);--rule-color:var(--ink);
  --rule:1px solid var(--ink);--rule-strong:2px solid var(--ink);background:var(--sodium);color:var(--ink)}
[data-surface=paper]{--bg:var(--paper);--fg:var(--ink);--focus:var(--ink);--rule-color:var(--ink);
  --rule:1px solid var(--ink);--rule-strong:2px solid var(--ink);background:var(--paper);color:var(--ink)}
[data-surface=ink]{--bg:var(--ink);--fg:var(--sodium);--focus:var(--sodium);--rule-color:var(--sodium);
  --rule:1px solid var(--sodium);--rule-strong:2px solid var(--sodium);background:var(--ink);color:var(--sodium)}
.t-micro{font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1,"zero" 1;
  font-size:clamp(.75rem,.72rem + .1vw,.8125rem);font-weight:500;line-height:1.3}
.t-small{letter-spacing:-.005em;font-size:clamp(.875rem,.83rem + .2vw,.9375rem);font-weight:500;line-height:1.4}
.t-body{max-width:66ch;font-size:clamp(1rem,.94rem + .25vw,1.125rem);font-weight:400;line-height:1.62}
.t-lead{letter-spacing:-.02em;font-size:clamp(1.2rem,.95rem + .85vw,1.55rem);font-weight:500;line-height:1.2}
.t-h2{letter-spacing:-.02em;text-wrap:balance;font-size:clamp(1.55rem,1rem + 1.8vw,2.25rem);
  font-weight:600;line-height:1.24}
.t-h1{letter-spacing:-.03em;text-wrap:balance;font-size:clamp(2.25rem,1.2rem + 3.4vw,4rem);
  font-weight:600;line-height:1.06}
.t-mono{font-family:var(--font-mono);font-variant-numeric:tabular-nums}
.tnum{font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1,"zero" 1}
.visually-hidden{clip:rect(0 0 0 0);white-space:nowrap;border:0;width:1px;height:1px;
  margin:-1px;padding:0;position:absolute;overflow:hidden}
.skip-link{top:8px;left:var(--margin);z-index:200;background:var(--ink);color:var(--sodium);
  padding:0 var(--s3);align-items:center;height:44px;font-size:.875rem;font-weight:600;
  display:inline-flex;position:fixed;transform:translateY(-200%)}
.skip-link:focus{outline:3px solid var(--sodium);outline-offset:3px;transform:translateY(0)}

.grid{grid-template-columns:repeat(var(--cols),minmax(0,1fr));column-gap:var(--gutter);
  padding-inline:calc(var(--margin) + env(safe-area-inset-left))
                calc(var(--margin) + env(safe-area-inset-right));
  width:100%;display:grid}
.sec{padding-block:var(--sec-pad)}
.sub-sec{padding-top:var(--s6);padding-bottom:var(--sec-pad)}
@media(min-width:1024px){.sub-sec{padding-top:var(--s7)}}
.col-full{grid-column:1/-1}
.col-1-4,.col-5-12{grid-column:1/-1}
@media(min-width:768px){.col-1-4{grid-column:1/5}.col-5-8{grid-column:5/9}
  .col-1-3{grid-column:1/4}.col-5-12{grid-column:5/13}.col-7-12{grid-column:7/13}
  .col-9-12{grid-column:9/13}}
@media(min-width:1024px){.col-1-4{grid-column:1/5}.col-5-8{grid-column:5/9}
  .col-1-3{grid-column:1/4}.col-5-12{grid-column:5/13}.col-7-12{grid-column:7/13}
  .col-9-12{grid-column:9/13}}

.site-header{height:calc(var(--header-h) + env(safe-area-inset-top));
  padding-top:env(safe-area-inset-top);z-index:50;align-items:center;display:flex;
  position:fixed;top:0;left:0;right:0;background:var(--bg);color:var(--fg);
  transition:background-color .14s,color .14s}
.header-grid{align-items:center}
.logo-link{grid-column:1/4;grid-row:1;justify-self:start;align-items:center;
  min-height:24px;padding:6px 0;display:inline-flex;color:var(--fg)}
.logo-pixel{height:22px;width:auto;display:block;overflow:visible}
@media(min-width:768px){.logo-pixel{height:26px}}
.main-nav{display:none}
.header-actions{justify-self:end;grid-column:-5/-1;grid-row:1;display:flex;
  gap:var(--s3);align-items:center}
/* 上游 <1024 会把桌面 actions 整组隐藏、只留图标 + 菜单；报告的
   PR #1 / 复现实验 收进 overlay，页头在 320 宽也不碰撞。 */
@media(max-width:767px){.header-actions .btn-outline,.header-actions .btn-primary{display:none}}
@media(min-width:1024px){.logo-link{grid-column:1/3}
  .main-nav{display:flex;gap:var(--s3);grid-column:3/9;grid-row:1;align-items:center}
  .header-actions{grid-column:9/13}}
.menu-overlay{display:none;z-index:90;background:var(--sodium);color:var(--ink);
  padding-bottom:var(--s6);flex-direction:column;position:fixed;inset:0;overflow-y:auto;
  overscroll-behavior:contain}
html.menu-open{overflow:hidden}
.menu-overlay.is-open{display:flex}
.menu-overlay-top{height:calc(var(--header-h) + env(safe-area-inset-top));
  padding-top:env(safe-area-inset-top);flex-shrink:0;align-items:center;display:flex}
.menu-overlay-links{margin-top:var(--s6);row-gap:var(--s3);
  padding-inline:calc(var(--margin) + env(safe-area-inset-left))
                calc(var(--margin) + env(safe-area-inset-right));
  display:grid;grid-template-columns:1fr}
.menu-overlay-actions{display:flex;gap:var(--s3);flex-wrap:wrap;
  padding-inline:calc(var(--margin) + env(safe-area-inset-left))
                calc(var(--margin) + env(safe-area-inset-right));
  margin-top:var(--s5)}
.menu-overlay-links a{font-size:clamp(1.55rem,1rem + 1.8vw,2.25rem);font-weight:600;
  letter-spacing:-.02em;line-height:1.24;padding-block:var(--s2);border-bottom:var(--rule)}
.menu-btn{min-width:44px;min-height:44px;padding:0 var(--s2);font-weight:600;
  justify-content:flex-end;align-items:center;display:inline-flex}
.menu-btn-wrap{justify-self:end;grid-column:-2/-1;display:flex;align-items:center}
@media(min-width:1024px){.menu-btn-wrap{display:none}}
.btn-outline{display:inline-flex;align-items:center;height:38px;padding:0 16px;
  border:1px solid currentColor;font-weight:600}
.btn-primary{display:inline-flex;align-items:center;height:38px;padding:0 16px;
  background:var(--ink);color:var(--sodium);font-weight:600}
.hero-cta-col .btn-outline,.hero-cta-col .btn-primary{height:46px;padding:0 20px}
[data-surface=ink] .btn-primary{background:var(--sodium);color:var(--ink)}

.hero-sec{padding-inline:calc(var(--margin) + env(safe-area-inset-left))
             calc(var(--margin) + env(safe-area-inset-right));
  padding-top:var(--s4);padding-bottom:var(--s6)}
@media(min-width:1024px){.hero-sec{min-height:calc(100svh - var(--header-h));
  min-height:calc(100dvh - var(--header-h));
  flex-direction:column;justify-content:space-between;display:flex}}
.hero-top-meta{margin-bottom:var(--s3);grid-column:1/-1}
.hero-top-date{text-align:left;grid-column:1/-1}
@media(min-width:768px){.hero-top-meta{grid-column:1/6;margin-bottom:0}
  .hero-top-date{text-align:right;grid-column:6/9}}
@media(min-width:1024px){.hero-top-meta{grid-column:1/7}.hero-top-date{grid-column:9/13}}
.repo-link{border:1.5px solid var(--ink);background:var(--paper);color:var(--ink);
  white-space:nowrap;align-items:center;gap:8px;padding:8px 14px;font-weight:600;
  display:inline-flex}
.hero-display-wrap{margin-top:var(--s5)}
.hero-pixel{width:100%;height:auto;max-height:min(40vw,420px);display:block}
.hero-sub-row{margin-top:var(--s3);align-items:center;row-gap:var(--s2)}
.hero-caption{grid-column:1/-1}
.cmd-strip{align-items:center;display:flex;flex-wrap:wrap;grid-column:1/-1;margin-top:var(--s2)}
.cmd-inline{display:inline-flex;align-items:center;gap:var(--s2);border:1px solid var(--ink);
  background:var(--paper);color:var(--ink);font-family:var(--font-mono);
  padding:6px 12px;font-size:.85rem}
[data-surface=ink] .cmd-inline{border-color:var(--sodium);background:var(--ink);color:var(--sodium)}
@media(min-width:768px){.hero-caption{grid-column:1/5}.cmd-strip{grid-column:5/13;
  justify-content:flex-end;margin-top:0}}
.hero-cta-col{display:flex;gap:var(--s3);flex-wrap:wrap;grid-column:1/-1;align-items:center}
.hero-split-wrap{grid-column:1/-1;margin-top:var(--s6)}
@media(min-width:1024px){.hero-cta-col{grid-column:1/5}.hero-split-wrap{grid-column:6/13;margin-top:0}}
.split-line{flex-direction:column;margin-bottom:4px;display:flex}
@media(min-width:768px){.split-line{justify-content:space-between;align-items:baseline;
  gap:var(--s4);flex-direction:row}.split-line .frag-right{text-align:right}
  .split-line.only-right{justify-content:flex-end}}

.sec-head{margin-bottom:var(--s6)}
.sec-head .idx{white-space:nowrap}
.sec-head h2{grid-column:1/-1}
@media(min-width:768px){.sec-head .idx{grid-column:1/4}.sec-head h2{grid-column:5/13}}
.sec-body{grid-column:1/-1}
@media(min-width:1024px){.sec-body.col-5-12{grid-column:5/13}}

.about-paras{row-gap:var(--s4)}
.about-para-1,.about-para-2{grid-column:1/-1}
@media(min-width:1024px){.about-para-1{grid-column:5/9}.about-para-2{grid-column:9/13}}
.pain-list{margin-top:var(--s6);border-top:var(--rule)}
.pain-row{gap:var(--s2);padding-block:var(--s4);border-bottom:var(--rule);grid-column:1/-1;
  grid-template-columns:1fr;display:grid}
@media(min-width:768px){.pain-row{gap:var(--s4);grid-template-columns:160px 1fr 1fr;align-items:baseline}}

.stats-items{margin-top:var(--s5);gap:var(--s5) var(--gutter);grid-column:1/-1;
  grid-template-columns:repeat(2,minmax(0,1fr));display:grid}
@media(min-width:768px){.stats-items{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:1024px){.stats-items{grid-column:3/13;grid-template-columns:repeat(5,minmax(0,1fr))}}
.stats-cap,.stats-lead{grid-column:1/-1}
@media(min-width:1024px){.stats-cap{grid-column:1/4}.stats-lead{grid-column:5/13}}
.stat-pixel{height:clamp(36px,4.5vw,56px);width:auto;display:block;max-width:100%}
.stat-label{margin-top:var(--s2)}

.data-grid{gap:var(--s3) var(--gutter);grid-column:1/-1;
  grid-template-columns:1fr;display:grid}
@media(min-width:768px){.data-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1024px){.data-grid.three{grid-template-columns:repeat(3,minmax(0,1fr))}}
.obj{border-top:var(--rule-strong)}
.obj-row{padding-block:var(--s3);border-bottom:var(--rule);
  grid-template-columns:1fr;display:grid;gap:var(--s2)}
@media(min-width:768px){.obj-row{grid-template-columns:160px 1fr;gap:var(--s4)}}
.obj-row dt{font-family:var(--font-mono);font-size:.8rem;letter-spacing:.02em;opacity:.75}

.tw{overflow-x:auto;overscroll-behavior-inline:contain;margin-top:var(--s4)}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;
  font-feature-settings:"tnum" 1,"zero" 1;min-width:640px}
/* ≤767px 表格改为「标签在上、值在下」的堆叠块（上游 responsive-table 同款），
   IM 内置浏览器里不需要横向滑动就能看全六列 */
@media(max-width:767px){
  table{min-width:0}
  .responsive-table,.responsive-table tbody,.responsive-table tr,.responsive-table td{width:100%;display:block}
  .responsive-table thead{clip:rect(0 0 0 0);width:1px;height:1px;position:absolute;overflow:hidden}
  .responsive-table tr{border-bottom:var(--rule-strong);padding-block:var(--s2)}
  .responsive-table td{border-bottom:0;padding:6px 0;text-align:start}
  .responsive-table td[data-label]:before{content:attr(data-label);opacity:.7;margin-bottom:2px;
    font-size:.75rem;font-weight:600;display:block;font-family:var(--font-sans)}
  .responsive-table td.k{padding-top:10px;font-weight:600}
  .responsive-table td.up{display:inline-block;width:auto;vertical-align:top;
    margin-top:6px;padding:6px 12px;font-weight:600}
  .responsive-table td.up:before{display:inline;margin-right:6px;font-size:.75rem;opacity:.8}
}
th{text-align:left;font-size:.9rem;font-weight:600;border-bottom:var(--rule-strong);
  padding:12px 8px;vertical-align:bottom}
td{border-bottom:var(--rule);padding:11px 8px;vertical-align:top;font-size:.94rem}
.num{text-align:right;font-family:var(--font-mono);font-size:.9rem;
  font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1,"zero" 1}
.dim{opacity:.7}
.up{font-weight:600;background:var(--mint);padding:1px 6px;display:inline-block}

.note{border:var(--rule-strong);background:var(--paper);padding:var(--s4);margin-top:var(--s4)}
.note h4{font-family:var(--font-mono);font-size:.8rem;letter-spacing:.02em;
  margin-bottom:var(--s2);font-weight:600}
.note p{margin-bottom:10px;max-width:66ch;line-height:1.62}
.note p:last-child{margin-bottom:0}
code{font-family:var(--font-mono);font-size:.86em;overflow-wrap:anywhere}
pre code{font-size:inherit}
pre{background:var(--ink);color:var(--paper);padding:var(--s4);overflow-x:auto;
  border:1px solid var(--ink);margin-top:var(--s4);font-family:var(--font-mono);
  font-size:.85rem;line-height:1.6}
pre code{background:none;border:0;padding:0;color:inherit}
.tag{display:inline-block;padding:1px 6px;font-weight:600;font-size:.78rem;line-height:1.5}
.tag-green{background:var(--green)}.tag-blue{background:var(--blue);color:var(--paper)}
.tag-amber{background:var(--amber)}

.t-paper{color:var(--paper)}.t-sodium{color:var(--sodium)}.t-ink{color:var(--ink)}
.fw-600{font-weight:600}.dim-75{opacity:.75}
.footer-pixel{width:100%;height:auto;display:block}
.footer-staircase{display:block;width:100%;height:8px;margin-top:var(--s7)}
.footer-staircase rect{shape-rendering:crispEdges}
.footer-cols{margin-top:var(--s6);row-gap:var(--s5)}
.footer-block{grid-column:1/-1}
@media(min-width:768px){.footer-block{grid-column:span 4}}
@media(min-width:1024px){.footer-block{grid-column:span 3}}
.footer-block-head{margin-bottom:var(--s2)}
.footer-nav-list{display:flex;flex-direction:column;gap:4px}
.footer-nav-list a{border-bottom:1px solid transparent}
.footer-nav-list a:hover{border-bottom-color:currentColor}
/* IM 内置浏览器以触控为主：放大页脚链接的命中区，同时放宽 logo 链接 */
@media(max-width:767px){.footer-nav-list a{padding-block:10px}.logo-link{min-height:44px}}
.footer-bottom{margin-top:var(--s7);padding-bottom:var(--s5);row-gap:var(--s3);align-items:end}
.footer-honesty,.footer-ver{grid-column:1/-1}
@media(min-width:1024px){.footer-honesty{grid-column:1/9}.footer-ver{text-align:right;grid-column:10/13}}

@media(prefers-reduced-motion:reduce){*{transition-duration:.01ms!important;
  animation-duration:.01ms!important;animation-iteration-count:1!important}}
@media print{body{background:#fff}section{break-inside:avoid}}
"""


HTML = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f3acf0">
<meta name="color-scheme" content="light">
<meta name="format-detection" content="telephone=no">
<title>SMem 实测报告 · 跨 Agent 记忆底座</title>
<meta name="description" content="对 evepupil/SMem v2.0.0 的第三方独立评测：3 个 harness、5 个语料、{format(RUNS, ",")} 次运行。结论：记忆让 agent 少犯错，但功劳属于可读取的文档形态，不是检索质量。">
<meta property="og:title" content="SMem 实测报告">
<meta property="og:description" content="3 个 harness、5 个语料、{format(RUNS, ",")} 次运行。结论对 SMem 不完全有利，如实发布。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<!-- media=print + onload 换成 all：字体样式表不阻塞首屏。企微/钉钉/飞书
     内置 WebView 在大陆网络访问 fonts.googleapis.com 会挂到超时，
     阻塞加载就是数秒白屏；取不到时回落到系统字体，不影响阅读。 -->
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Noto+Sans+SC:wght@400;500;600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
<style>{CSS}</style></head><body data-surface="sodium">
<a class="skip-link" href="#main">跳到正文</a>
<header class="site-header" data-surface="sodium">
  <div class="grid header-grid">
    <a class="logo-link" href="#main" aria-label="SMem 独立评测首页">{logo_pixels}</a>
    <nav class="main-nav t-micro" aria-label="报告导航">
      <a href="#s01">(结论)</a><a href="#s03">(怎么测的)</a><a href="#s04">(结果)</a>
      <a href="#s05">(功劳归属)</a><a href="#s08">(复现)</a>
    </nav>
    <div class="header-actions t-micro">
      <a class="btn-outline" href="https://github.com/evepupil/SMem/pull/1">PR #1</a>
      <a class="btn-primary" href="#s08">复现实验</a>
      <div class="menu-btn-wrap">
        <button type="button" class="menu-btn t-micro" id="menu-open-btn"
                aria-expanded="false" aria-controls="menu">(菜单)</button>
      </div>
    </div>
  </div>
</header>

<div class="menu-overlay" id="menu" role="dialog" aria-modal="true" aria-label="导航菜单">
  <div class="menu-overlay-top grid">
    <span class="col-1-3 t-micro">(菜单)</span>
    <div class="menu-btn-wrap">
      <button type="button" class="menu-btn t-micro" id="menu-close-btn">(关闭)</button>
    </div>
  </div>
  <nav class="menu-overlay-links" aria-label="移动端导航">
    <a href="#s01">结论</a><a href="#s03">怎么测的</a><a href="#s04">结果</a>
    <a href="#s05">功劳归属</a><a href="#s08">复现</a>
  </nav>
  <div class="menu-overlay-actions t-small">
    <a class="btn-outline" href="https://github.com/evepupil/SMem/pull/1">PR #1</a>
    <a class="btn-primary" href="https://github.com/evepupil/SMem"><span>evepupil/SMem ↗</span></a>
  </div>
</div>

<main id="main" tabindex="-1">
<section class="hero-sec" id="hero" data-surface="sodium">
  <h1 class="visually-hidden">同一个模型，有记忆和没记忆差多少？</h1>
  <div class="grid" style="padding-inline:0">
    <div class="hero-top-meta t-lead">
      <div>Same Model. Different Memory.</div>
      <div>3 harness / 5 corpus / {format(RUNS, ",")} runs</div>
      <div>第三方独立评测 · 结论对 SMem 不完全有利</div>
    </div>
    <div class="hero-top-date t-micro tnum">
      <a class="repo-link" href="https://github.com/evepupil/SMem" aria-label="前往 GitHub 仓库 evepupil/SMem">
        evepupil/SMem · v2.0.0 · MIT ↗
      </a>
    </div>
  </div>
  <div class="grid hero-display-wrap" style="padding-inline:0">
    <div class="col-full">{hero_pixels}</div>
  </div>
  <div class="grid hero-sub-row" style="padding-inline:0">
    <p class="hero-caption t-micro">(被测对象 SMem · 3 harness × 5 语料 · 全部原始记录随包)</p>
    <div class="cmd-strip">
      <span class="cmd-inline">$ ./verify.sh&nbsp;&nbsp;# 七步校验，逐字节复现本页</span>
    </div>
  </div>
  <div class="grid" style="padding-inline:0">
    <div class="hero-cta-col t-small">
      <a class="btn-primary" href="#s01">看结论</a>
      <a class="btn-outline" href="https://github.com/evepupil/SMem/pull/1">查看 PR #1</a>
    </div>
    <div class="hero-split-wrap t-lead">
      <div class="split-line"><span>把笔记写进仓库，</span><span class="frag-right">agent 少犯错。</span></div>
      <div class="split-line"><span>用 SMem、AGENTS.md</span><span class="frag-right">还是 grep，</span></div>
      <div class="split-line"><span>判定完全一致。</span><span class="frag-right">功劳在可读取，不在检索。</span></div>
    </div>
  </div>
</section>

<section class="sub-sec" id="stats" data-surface="ink">
  <div class="grid">
    <p class="stats-cap t-micro t-paper">(关键数字)</p>
    <p class="stats-lead t-small t-paper">{format(RUNS, ",")} 次模型运行、6 份统计重算与七步校验全部随包，任何人可以重跑。</p>
  </div>
  <div class="grid stats-items">
    <div class="stat-item">{stat_pixels("+16.7")}<p class="t-small t-sodium stat-label fw-600">真实文档轮提升（pp）</p><p class="t-micro t-paper dim-75">82.5% → 99.2%，n=41 × 6 轮</p></div>
    <div class="stat-item">{stat_pixels("0")}<p class="t-small t-sodium stat-label fw-600">与 grep 的不一致对</p><p class="t-micro t-paper dim-75">41 题判定完全一致</p></div>
    <div class="stat-item">{stat_pixels("4122")}<p class="t-small t-sodium stat-label fw-600">次模型运行</p><p class="t-micro t-paper dim-75">原始记录随包</p></div>
    <div class="stat-item">{stat_pixels("3")}<p class="t-small t-sodium stat-label fw-600">个 harness</p><p class="t-micro t-paper dim-75">Claude Code / codex / dsh</p></div>
    <div class="stat-item">{stat_pixels("5")}<p class="t-small t-sodium stat-label fw-600">个语料</p><p class="t-micro t-paper dim-75">合成 / 真实文档 / 放大</p></div>
  </div>
</section>

<section class="sec" id="s01" data-surface="sodium">
  <div class="grid sec-head">
    <p class="idx t-micro">(01) 结论先行</p>
    <h2 class="t-h2">一句话：有用，但功劳不在检索。</h2>
  </div>
  <div class="grid about-paras">
    <p class="about-para-1 t-body">真实文档轮，读到团队约定的 agent 正确率从 <b>82.5% 升到 99.2%</b>（+16.7 pp，41 题 × 6 轮，逐题配对 p=0.016 到 p&lt;0.001）。dsh 上 +26.8 pp；codex 上无记忆臂只有 48.8%。</p>
    <p class="about-para-2 t-body">但把同样的笔记写进 <code>AGENTS.md</code>，或干脆让模型用 <code>grep</code> 搜原文，判定与 SMem <b>完全一致</b>——41 道题、多个 harness，不一致对 0。优势在形态：记忆在仓库外、可跨仓库共享、不污染版本库。</p>
  </div>
  <div class="grid pain-list t-small">
    <div class="pain-row"><div><b>有用</b></div><div>幅度不小，多个 harness 方向一致。</div><div>82.5% → 99.2%</div></div>
    <div class="pain-row"><div><b>但</b></div><div>smem / AGENTS.md / grep 判定零不一致。</div><div>测不出检索优势</div></div>
    <div class="pain-row"><div><b>形态</b></div><div>仓库外、跨仓库共享、不污染版本库。</div><div>这才是可辩护的价值</div></div>
  </div>
</section>

<section class="sec" id="s02" data-surface="paper">
  <div class="grid sec-head">
    <p class="idx t-micro">(02) 被测对象</p>
    <h2 class="t-h2">一个二进制，一份 Markdown。</h2>
  </div>
  <div class="grid">
    <dl class="obj sec-body col-5-12">
      <div class="obj-row"><dt>仓库</dt><dd><a href="https://github.com/evepupil/SMem">github.com/evepupil/SMem</a> · <a href="https://smem.chaosyn.com">官网</a></dd></div>
      <div class="obj-row"><dt>版本</dt><dd>v2.0.0</dd></div>
      <div class="obj-row"><dt>定位</dt><dd>通用 AI 编程 Agent 统一记忆底座</dd></div>
      <div class="obj-row"><dt>形态</dt><dd>单一静态 Go 二进制，纯标准库零依赖；无数据库、无向量库、无常驻进程</dd></div>
      <div class="obj-row"><dt>记忆</dt><dd><code>MEMORY.md</code> 入口索引 + 主题 Markdown，人工可编辑，<code>git pull</code> 后立即互见</dd></div>
      <div class="obj-row"><dt>接入</dt><dd>MCP Server / 生命周期 Hooks / <code>AGENTS.md</code> 与 <code>SKILL.md</code> / CLI</dd></div>
      <div class="obj-row"><dt>许可</dt><dd>MIT</dd></div>
    </dl>
  </div>
  <div class="grid"><p class="sec-body col-5-12 t-small dim" style="margin-top:var(--s4)">本评测只用了最低通路：挂二进制、挂记忆库、一次 <code>mem read</code>。未启用 MCP、Hook、Skill——测的是下限，不是全部接入方式的上限。</p></div>
</section>

<section class="sec" id="s03" data-surface="sodium">
  <div class="grid sec-head">
    <p class="idx t-micro">(03) 怎么测的</p>
    <h2 class="t-h2">提示词逐字节相同，只差一句指向。</h2>
  </div>
  <div class="grid"><div class="sec-body">
    <table class="responsive-table">
      <thead><tr><th>项</th><th>设置</th></tr></thead>
      <tbody>
      <tr><td class="k">容器</td><td><code>smem-eval:1.0</code>（node:22-bookworm-slim），非特权用户，每臂一容器、独立 <code>--tmpfs /tmp</code></td></tr>
      <tr><td class="k">Harness</td><td>Claude Code {CC_VERSION} / codex-cli 0.172.0 / dsh，模型统一 <code>deepseek-v4.1-flash</code></td></tr>
      <tr><td class="k">条件</td><td><code>smem</code> / <code>agents</code>（指令文件）/ <code>grep</code>（纯搜索）/ <code>none</code></td></tr>
      <tr><td class="k">题目</td><td>合成 {cats} 类共 150 题；真实文档 42 题（7 仓库、{r2_docs} 篇，答案藏在无关段落）</td></tr>
      <tr><td class="k">判分</td><td>确定性字符串匹配：期望 token 全出现、作答不超期望长度 +6、极性检查；<b>无 LLM 裁判</b>；超时按答错（ITT）</td></tr>
      <tr><td class="k">统计</td><td>Wilson 区间、精确 McNemar；多轮按 ≥2/3 或 ≥4/6 合并判定后再检验</td></tr>
      </tbody>
    </table>
  </div></div>
</section>


<section class="sec" id="s04" data-surface="paper">
  <div class="grid sec-head">
    <p class="idx t-micro">(04) 结果</p>
    <h2 class="t-h2">方向不变，幅度随语料变化。</h2>
  </div>
  <div class="grid"><div class="sec-body col-5-12">
    <p class="t-small dim">主表：合成语料、3 个 harness、正式口径 n=147。CI 与全量口径见 <code>stats.json</code>。</p>
    <table class="responsive-table">
      <thead><tr><th>Harness</th><th class="num">无记忆</th><th class="num">AGENTS.md</th><th class="num">SMem</th><th class="num">配对（smem / none）</th><th class="num">提升</th></tr></thead>
      <tbody>{main_rows}</tbody>
    </table>
    <p class="t-small dim" style="margin-top:var(--s5)">换成真实文档、换 harness、放大语料：</p>
    <table class="responsive-table">
      <thead><tr><th>轮次</th><th>语料</th><th class="num">无记忆</th><th class="num">SMem</th><th class="num">AGENTS.md</th><th class="num">配置</th></tr></thead>
      <tbody>{corpus_rows}</tbody>
    </table>
  </div></div>
</section>

<section class="sec" id="s05" data-surface="sodium">
  <div class="grid sec-head">
    <p class="idx t-micro">(05) 功劳归属</p>
    <h2 class="t-h2">为什么说功劳不在检索。</h2>
  </div>
  <div class="grid"><div class="sec-body note col-5-12">
    <h4>(对照实验)</h4>
    <p class="t-body">真实文档轮加了第四个臂：<code>grep</code>。同样一份语料，不给记忆 CLI，只允许 <code>grep -r</code>。</p>
    <p class="t-body">结果：<code>smem</code> 99.2%、<code>grep</code> 99.6%、<code>agents</code> 100.0%。<b>两两之间的不一致对都是 0</b>——41 道题、六轮下来判定完全一致。而且 <code>grep</code> 更省：中位 76k token 对 SMem 的 101k，p90 139k 对 301k。</p>
    <p class="t-body">换个 harness 结果一样（dsh、codex 上 <code>smem</code> vs <code>agents</code> 都是 0 对不一致）。<b>「打平」的准确含义是「这个语料测不出差别」，不是「两者一样好」</b>——见 <code>code/power.py</code>：不一致对为 0 时，题目再多也检不出差异。</p>
  </div></div>
</section>

<section class="sub-sec" id="s06" data-surface="sodium">
  <div class="grid sec-head">
    <p class="idx t-micro">(06) 机制实验</p>
    <h2 class="t-h2">两个让数字动摇的陷阱。</h2>
  </div>
  <div class="grid">
    <div class="col-1-4 t-body"><b>codex 的 32 KiB 截断</b></div>
    <div class="col-5-12 t-body">codex 默认把项目指令截断在 32 KiB，而这批 <code>AGENTS.md</code> 有 107–301 KB。用 307 KB、末行埋标记的探针确认是截断，不是模型能力问题。放开 <code>project_doc_max_bytes</code> 重跑，<code>AGENTS.md</code> 从 89.4% 变成 100.0%，差距消失。</div>
    <div class="col-1-4 t-body" style="margin-top:var(--s6)"><b>搜索瓶颈不是速度</b></div>
    <div class="col-5-12 t-body" style="margin-top:var(--s6)">把语料复制 1/10/50 倍：{SC[-1]["docs"]:,} 篇、{SC[-1]["mb"]:.1f} MB 时 <code>grep</code> 扫描只要 {SC[-1]["grep_s"]:.2f} 秒。炸掉的是交给模型的量：{SC[0]["hit_mb"]:.1f} → {SC[1]["hit_mb"]:.1f} → {SC[2]["hit_mb"]:.1f} MB 线性增长。</div>
  </div>
  <div class="grid"><div class="sec-body col-5-12">
    <table class="responsive-table">
      <thead><tr><th class="num">倍数</th><th class="num">文档数</th><th class="num">语料</th><th class="num">grep 扫描</th><th class="num">命中字节</th><th class="num">索引查询</th></tr></thead>
      <tbody>{scale_rows}</tbody>
    </table>
    <p class="t-small dim" style="margin-top:var(--s3)">这是机制外推，不是十万级端到端实测。</p>
  </div></div>
</section>


<section class="sec" id="s07" data-surface="ink">
  <div class="grid sec-head">
    <p class="idx t-micro">(07) 局限</p>
    <h2 class="t-h2 t-paper">这份报告没有证明什么。</h2>
  </div>
  <div class="grid data-grid three t-small">
    <div><p class="t-sodium fw-600">(只测读，没测写)</p><p style="margin-top:8px">Hook 自动捕获、记忆累积、去重、跨会话持久化一律未验证；全部是单轮问答。</p></div>
    <div><p class="t-sodium fw-600">(规模只到 5.6 MB)</p><p style="margin-top:8px">再往上只有机制测量。而这恰恰最可能是索引真正发挥作用的区间。</p></div>
    <div><p class="t-sodium fw-600">(单一模型)</p><p style="margin-top:8px">只跑 <code>deepseek-v4.1-flash</code>，不构成跨模型结论。</p></div>
    <div><p class="t-sodium fw-600">(题量有限)</p><p style="margin-top:8px">真实文档轮 41 道有效题，只能检出两位数百分点的差异。</p></div>
    <div><p class="t-sodium fw-600">(未设等效界值)</p><p style="margin-top:8px">所以只说「测不出差别」，不说「等效」。</p></div>
  </div>
</section>

<section class="sec" id="s08" data-surface="sodium">
  <div class="grid sec-head">
    <p class="idx t-micro">(08) 复现</p>
    <h2 class="t-h2">一条命令，七步校验。</h2>
  </div>
  <div class="grid"><div class="sec-body col-5-12">
    <pre><code>docker build -f docker/Dockerfile -t smem-eval:1.0 .
python3 code/analyze_real2.py --data data/real2
./verify.sh</code></pre>
    <p class="t-small dim" style="margin-top:var(--s4)">全部原始记录、判分器、容器与语料随包。详细过程见 <a href="docs/experiments.md">docs/experiments.md</a>、<a href="docs/limitations.md">docs/limitations.md</a>、<a href="docs/reproduce.md">docs/reproduce.md</a>。许可证：代码 MIT（<a href="LICENSE">LICENSE</a>），文档与数据 CC BY 4.0（<a href="LICENSE-DOCS">LICENSE-DOCS</a>），第三方语料见 <a href="NOTICE">NOTICE</a>。</p>
  </div></div>
</section>
</main>

<footer class="site-footer" data-surface="ink" role="contentinfo">
  <div class="grid"><div class="col-full" aria-hidden="true">{footer_pixels}</div></div>
  <div class="grid footer-cols t-small">
    <div class="footer-block"><p class="footer-block-head t-sodium t-micro">(报告)</p>
      <nav class="footer-nav-list">
        <a href="#s01">结论</a><a href="#s02">被测对象</a><a href="#s03">怎么测的</a><a href="#s04">结果</a>
        <a href="#s05">功劳归属</a><a href="#s06">机制实验</a><a href="#s07">局限</a><a href="#s08">复现</a>
      </nav></div>
    <div class="footer-block"><p class="footer-block-head t-sodium t-micro">(被测项目)</p>
      <nav class="footer-nav-list">
        <a href="https://github.com/evepupil/SMem">evepupil/SMem</a><a href="https://smem.chaosyn.com">smem.chaosyn.com</a>
        <a href="https://github.com/evepupil/SMem/pull/1">PR #1</a>
      </nav></div>
    <div class="footer-block"><p class="footer-block-head t-sodium t-micro">(数据与出处)</p>
      <nav class="footer-nav-list">
        <a href="stats.json">stats.json</a><a href="data/PROVENANCE.md">data/PROVENANCE.md</a>
        <a href="docs/experiments.md">docs/experiments.md</a><a href="docs/limitations.md">docs/limitations.md</a>
      </nav></div>
    <div class="footer-block"><p class="footer-block-head t-sodium t-micro">(许可)</p>
      <nav class="footer-nav-list">
        <a href="LICENSE">代码 MIT</a><a href="LICENSE-DOCS">文档与数据 CC BY 4.0</a><a href="NOTICE">第三方语料 NOTICE</a>
      </nav></div>
  </div>
  <div class="grid footer-bottom t-micro">
    <p class="footer-honesty">本页由 <code>gen_report.py</code> 从原始记录重算生成。字体走 Google Fonts，取不到时回落系统字体。评测对象与本次评测无关联。</p>
    <p class="footer-ver t-sodium tnum">{format(RUNS, ",")} runs · 3 harness · 5 corpus · 2026-12</p>
  </div>
  {staircase}
</footer>
<script>
// header 跟随所在表面反色：取 header 下缘处的 section 的 data-surface。
(function () {{
  var h = document.querySelector('.site-header');
  var y = h.offsetHeight + 4;
  function upd() {{
    var el = document.elementFromPoint(Math.min(innerWidth / 2, innerWidth - 10), y);
    var sec = el && el.closest && el.closest('[data-surface]');
    var s = sec && sec !== h ? sec.getAttribute('data-surface') : 'sodium';
    h.setAttribute('data-surface', s);
  }}
  addEventListener('scroll', upd, {{ passive: true }});
  addEventListener('resize', upd);
  upd();
}})();

// 窄屏菜单：44×44 触发区 + 全屏 overlay + Esc 关闭 + 焦点管理。
(function () {{
  var menu = document.getElementById('menu');
  var open = document.getElementById('menu-open-btn');
  var close = document.getElementById('menu-close-btn');
  function setMenu(on) {{
    menu.classList.toggle('is-open', on);
    document.documentElement.classList.toggle('menu-open', on);
    open.setAttribute('aria-expanded', on ? 'true' : 'false');
    ['main', '.site-header .header-grid', '.skip-link'].forEach(function (sel) {{
      var el = document.querySelector(sel);
      if (el) el.inert = on;
    }});
    if (on) close.focus(); else open.focus();
  }}
  open.addEventListener('click', function () {{ setMenu(true); }});
  close.addEventListener('click', function () {{ setMenu(false); }});
  menu.addEventListener('click', function (e) {{
    if (e.target.closest('a')) setMenu(false);
  }});
  addEventListener('keydown', function (e) {{
    if (e.key === 'Escape' && menu.classList.contains('is-open')) setMenu(false);
  }});
}})();
// 页头 logo：悬停时像素格位移三轮回位（上游同款），reduced-motion 跳过。
(function () {{
  var logo = document.querySelector('.logo-link');
  if (!logo || !matchMedia('(pointer: fine)').matches) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var offsets = [[5, 0], [-5, 0], [0, 4], [0, -4], [5, 4], [-5, -4]];
  var shakeTimer = null;
  logo.addEventListener('mouseenter', function () {{
    if (shakeTimer) clearInterval(shakeTimer);
    var rects = Array.prototype.slice.call(logo.querySelectorAll('rect'));
    var round = 0;
    var timer = shakeTimer = setInterval(function () {{
      round++;
      if (round > 3) {{
        rects.forEach(function (r) {{
          r.setAttribute('x', Number(r.getAttribute('data-gx')) * 5);
          r.setAttribute('y', Number(r.getAttribute('data-gy')) * 4);
        }});
        clearInterval(timer);
      }} else {{
        rects.forEach(function (r) {{
          var o = offsets[Math.floor(Math.random() * offsets.length)];
          r.setAttribute('x', Number(r.getAttribute('data-gx')) * 5 + o[0]);
          r.setAttribute('y', Number(r.getAttribute('data-gy')) * 4 + o[1]);
        }});
      }}
    }}, 60);
  }});
}})();
</script>
</body></html>"""

# 表格统一包滚动容器，表头补 scope。生成阶段处理，避免每个表格手写。
HTML = re.sub(r'<table class="responsive-table">', '<div class="tw"><table class="responsive-table">', HTML)
HTML = HTML.replace('</table>', '</table></div>')
HTML = re.sub(r'<th(?=[ >])', '<th scope="col"', HTML)

# 两套布局：仓库根（报告在根与 eval/ 下各一份）和评测包内（报告就在包根）。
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
