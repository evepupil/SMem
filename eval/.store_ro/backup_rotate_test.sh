#!/usr/bin/env bash
# 备份轮转逻辑的独立测试（不碰生产、不需要 docker）。
#
# 用法：./backup_rotate_test.sh
#
# 为什么单独测轮转：这段逻辑删的是**唯一不可再生数据**的副本。
# 删错了不会报错、不会有人发现，只会在真要恢复那天才暴露。
# 而它又很容易写错——"取最新 N 份"看起来简单，但"最新"的判据
# 一旦用了 mtime，时钟回拨或 scp 过文件之后就会把最新的当最旧删掉。
set -uo pipefail

PASS=0; FAIL=0
ok()   { PASS=$((PASS+1)); printf '  \033[1;32m✓\033[0m %s\n' "$*"; }
bad()  { FAIL=$((FAIL+1)); printf '  \033[1;31m✗\033[0m %s\n' "$*"; }

# rotate <目录> <保留份数>：与 backup.sh 里的实现保持同一逻辑。
# 若改了 backup.sh 的轮转代码，这里必须同步——否则测试测的是另一份实现。
rotate() {
  local dir="$1" keep="$2"
  ( cd "$dir" && ls -1 exam-*.db 2>/dev/null || true ) | sort -r | tail -n +"$((keep + 1))" |
    while IFS= read -r old; do
      [ -n "$old" ] || continue
      rm -f "$dir/$old"
    done
}

fresh() { rm -rf "$1"; mkdir -p "$1"; }

echo "备份轮转测试"

# --- 1. 基本：保留最新 N 份 ---
T=$(mktemp -d); fresh "$T"
for t in 20261130-090701 20261130-100701 20261130-110701 20261130-120701 20261130-130701; do
  : > "$T/exam-$t.db"
done
rotate "$T" 3
got=$(cd "$T" && ls -1 exam-*.db | sort | tr '\n' ' ')
want="exam-20261130-110701.db exam-20261130-120701.db exam-20261130-130701.db "
[ "$got" = "$want" ] && ok "保留最新 3 份" || bad "保留最新 3 份：得到 [$got]，应为 [$want]"
rm -rf "$T"

# --- 2. 时钟回拨：最旧的备份带着最新 mtime，不能被当成最新的保留 ---
# 这是本测试的核心用例：用 mtime 排序的实现会在这里删错文件。
T=$(mktemp -d); fresh "$T"
for t in 20261130-090701 20261130-100701 20261130-110701; do
  : > "$T/exam-$t.db"
done
touch -t 203001010000 "$T/exam-20261130-090701.db"   # 最旧→mtime 最新
rotate "$T" 2
got=$(cd "$T" && ls -1 exam-*.db | sort | tr '\n' ' ')
want="exam-20261130-100701.db exam-20261130-110701.db "
[ "$got" = "$want" ] && ok "时钟回拨时仍保留真正最新的 2 份" \
                     || bad "时钟回拨后保留了 [$got]，应为 [$want]（按 mtime 排序会删错）"
rm -rf "$T"

# --- 3. 份数少于保留值：一份都不删 ---
T=$(mktemp -d); fresh "$T"
: > "$T/exam-20261130-100701.db"; : > "$T/exam-20261130-110701.db"
rotate "$T" 5
n=$(cd "$T" && ls -1 exam-*.db | wc -l | tr -d ' ')
[ "$n" = "2" ] && ok "少于保留份数时不删任何文件" || bad "应保留 2 份，实际 $n"
rm -rf "$T"

# --- 4. 目录空：不报错、不删任何东西 ---
T=$(mktemp -d); fresh "$T"
rotate "$T" 3
rc=$?
[ "$rc" = "0" ] && ok "空目录不报错" || bad "空目录返回 $rc"
rm -rf "$T"

# --- 5. 只删 exam-*.db，不碰其他文件 ---
T=$(mktemp -d); fresh "$T"
for t in 20261130-090701 20261130-100701 20261130-110701 20261130-120701; do
  : > "$T/exam-$t.db"
done
: > "$T/backup.log"; : > "$T/pre-audit.db"; : > "$T/offsite.log"
rotate "$T" 2
[ -f "$T/backup.log" ] && [ -f "$T/pre-audit.db" ] && [ -f "$T/offsite.log" ] \
  && ok "日志与手工快照未被删除" || bad "误删了非定时备份文件"
rm -rf "$T"

printf '\n通过 %d，失败 %d\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
