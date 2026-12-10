#!/bin/sh
# 一键复现校验：数据自检 + 清单完整性 + 统计可复现 + 报告逐字节一致。
# 任何一步失败即以非零退出。
set -eu
cd "$(dirname "$0")"

fail=0
say() { printf '%s\n' "$*"; }

say "== 1/7 数据自检 =="
if python3 code/check_data.py >/tmp/dsh_check_data.log 2>&1; then
  say "  $(tail -1 /tmp/dsh_check_data.log)"
else
  say "  失败："
  sed 's/^/  /' /tmp/dsh_check_data.log
  fail=1
fi

say "== 2/7 答案键变体校验 =="
# A key that grades itself but rejects "The answer is yes." or "npm" for "npm/"
# is a silent points leak: it costs accuracy without any error surfacing.
if python3 code/check_variants.py >/tmp/dsh_check_variants.log 2>&1; then
  say "  $(head -1 /tmp/dsh_check_variants.log)"
else
  say "  失败："
  sed 's/^/  /' /tmp/dsh_check_variants.log | head -20
  fail=1
fi

say "== 3/7 文档数字校对 =="
# stats.json 每次重算都会变，散文里的数字却靠手改。这一层保证两者不脱节。
if python3 code/check_docs_numbers.py >/tmp/dsh_check_docs.log 2>&1; then
  say "  $(head -1 /tmp/dsh_check_docs.log)"
else
  say "  失败："
  sed 's/^/  /' /tmp/dsh_check_docs.log | head -20
  fail=1
fi

say "== 4/7 清单校验 =="
d=$(shasum -a 256 -c data/MANIFEST.sha256 2>/dev/null | grep -c ': OK' || true)
c=$(shasum -a 256 -c corpus/MANIFEST.sha256 2>/dev/null | grep -c ': OK' || true)
rc=$(cd data/real2/corpus && shasum -a 256 -c MANIFEST.sha256 2>/dev/null | grep -c ': OK' || true)
ra=$(cd data/real2/agents && shasum -a 256 -c MANIFEST.sha256 2>/dev/null | grep -c ': OK' || true)
rm=$(cd data/model_pro && shasum -a 256 -c MANIFEST.sha256 2>/dev/null | grep -c ': OK' || true)
dn=$(grep -c . data/MANIFEST.sha256)
cn=$(grep -c . corpus/MANIFEST.sha256)
say "  data   $d/$dn"
say "  corpus $c/$cn"
say "  真实文档语料 $rc/144  指令文件 $ra/14  跨模型记录 $rm/13"
[ "$d" = "$dn" ] || fail=1
[ "$c" = "$cn" ] || fail=1
[ "$rc" = "144" ] || fail=1
[ "$ra" = "14" ] || fail=1
[ "$rm" = "13" ] || fail=1

say "== 5/7 统计重算 =="
tmp=$(mktemp -d)
cp stats.json "$tmp/stats.json"
cp data/real2/stats.json "$tmp/real2.json"
cp data/scale/stats.json "$tmp/scale.json"
# 后面三轮的 stats 也是公布数字的来源，同样每次重算并比对：只要有一轮悄悄变了
# 而文档没跟着改，check_docs_numbers 未必抓得到（它只钉了几个数）。
cp data/big/stats.json "$tmp/big.json"
cp data/shuf/stats.json "$tmp/shuf.json"
cp data/real_x/stats.json "$tmp/real_x.json"
# 这个脚本既能从仓库根跑，也能从评测包内跑（cd eval && ./verify.sh）。
# 两种布局的文件位置不同，先探测再取。
if [ -f eval/index.html ]; then
  PAGE=$(pwd)/eval/index.html; PAGE2=$(pwd)/eval/report.html; REPORT=$(pwd)/report.html
else
  PAGE=$(pwd)/index.html; PAGE2=$(pwd)/report.html; REPORT=$(pwd)/report.html
fi
cp "$REPORT" "$tmp/report.html"
cp "$PAGE" "$tmp/eval_index.html"
cp "$PAGE2" "$tmp/eval_report.html"
python3 code/analyze.py >/dev/null || fail=1
python3 code/analyze_real2.py >/dev/null || fail=1
python3 code/analyze_scale.py --scale data/scale >/dev/null || fail=1
if cmp -s "$tmp/stats.json" stats.json; then say "  stats.json 可复现"; else say "  stats.json 不一致"; fail=1; fi
if cmp -s "$tmp/real2.json" data/real2/stats.json; then say "  data/real2/stats.json 可复现"; else say "  data/real2/stats.json 不一致"; fail=1; fi
if cmp -s "$tmp/scale.json" stats_scale.json; then say "  data/scale/stats.json 可复现"; else say "  data/scale/stats.json 不一致"; fail=1; fi
for r in big shuf real_x; do
  python3 code/analyze_real2.py --data "data/$r" >/dev/null || fail=1
  if cmp -s "$tmp/$r.json" "data/$r/stats.json"; then
    say "  data/$r/stats.json 可复现"
  else
    say "  data/$r/stats.json 不一致"; fail=1
  fi
done

say "== 6/7 报告与出处重生成 =="
python3 gen_report.py >/dev/null || fail=1
if cmp -s "$tmp/report.html" "$REPORT"; then say "  report.html 逐字节一致"; else say "  report.html 不一致"; fail=1; fi
if cmp -s "$tmp/eval_index.html" "$PAGE"; then say "  index.html 逐字节一致"; else say "  index.html 不一致"; fail=1; fi
# 出处表列出每个产物由哪个脚本、读哪些文件生成，并给输入集合算摘要。
# 手改它没有意义：这里重算一次再比对。
cp data/PROVENANCE.md "$tmp/PROVENANCE.md" 2>/dev/null || true
python3 code/gen_provenance.py >/dev/null || fail=1
if cmp -s "$tmp/PROVENANCE.md" data/PROVENANCE.md; then
  say "  data/PROVENANCE.md 逐字节一致"
else
  say "  出处表过期：数据或脚本变了，重跑 python3 code/gen_provenance.py"
  fail=1
fi

say "== 7/7 清理 =="
rm -rf "$tmp" /tmp/dsh_check_data.log stats_scale.json code/__pycache__ docker/__pycache__ 2>/dev/null || true
if [ "$fail" -eq 0 ]; then say "全部通过"; else say "存在失败项"; fi
exit "$fail"
