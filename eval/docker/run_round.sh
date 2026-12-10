#!/bin/bash
# One entry point for every published round. All three run in the same image;
# what changes is which corpus and which question set gets mounted.
#
#   ./docker/run_round.sh main                      # 150 questions, 9 arms
#   ./docker/run_round.sh real  --reps 6            # real documents, 42 questions
#   ./docker/run_round.sh scale                     # 1200 notes per repository
#
# Why this exists: the main table was always containerised, but the
# real-documentation and scale rounds ran directly on the evaluation host, with
# hand-built stores that were deleted afterwards. Anyone reproducing the package
# today could rerun one round and not the other two. Unifying the runtime is the
# point -- one image, one mount rule, three rounds.
#
# Arms can be narrowed:
#   ./docker/run_round.sh real --arms "codex_smem codex_none" --reps 1
set -euo pipefail

ROUND=${1:?usage: run_round.sh <main|real|scale> [--reps N] [--arms LIST]}
shift

REPS=1
ARMS=""
while [ $# -gt 0 ]; do
  case "$1" in
    --reps) REPS=$2; shift 2 ;;
    --arms) ARMS=$2; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 1 ;;
  esac
done

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=${EVAL_ROOT:-$(cd "$HERE/.." && pwd)}
IMAGE=${IMAGE:-smem-eval:1.0}

# Question file per round; ids.txt narrows it, this is the full set the runner reads.
QUESTIONS=${QUESTIONS:-}
case "$ROUND" in
  main)
    [ -n "$QUESTIONS" ] || QUESTIONS=$ROOT/data/questions.json
    IDS=$ROOT/data/all150.ids
    [ -f "$IDS" ] || python3 -c "
import json
qs=json.load(open('$ROOT/data/questions.json'))
open('$IDS','w').write('\n'.join(q['id'] for q in qs)+'\n')
print('generated %s (%d ids)' % ('$IDS', len(qs)))"
    R_REPOS=${REPOS:-$ROOT/repos}
    R_AGENTS=${REPOS_AGENTS:-$ROOT/repos_agents}
    R_STORE=${STORE:-$ROOT/store}
    ;;
  real)
    # Produced by ./code/prepare_real_round.sh
    W=${REAL_WORK:?set REAL_WORK to a directory built by code/prepare_real_round.sh}
    [ -n "$QUESTIONS" ] || QUESTIONS=$ROOT/data/real2/questions.json
    IDS=$W/ids/ids.txt
    R_REPOS=$W/repos_nodocs
    R_AGENTS=$W/repos_nodocs_agents
    R_STORE=$W/store
    ;;
  scale)
    W=${SCALE_WORK:?set SCALE_WORK to a directory built by code/prepare_scale_round.sh}
    IDS=$ROOT/data/all150.ids
    [ -f "$IDS" ] || python3 -c "
import json
qs=json.load(open('$ROOT/data/questions.json'))
open('$IDS','w').write('\n'.join(q['id'] for q in qs)+'\n')
print('generated %s (%d ids)' % ('$IDS', len(qs)))"
    R_REPOS=${REPOS:-$ROOT/repos}
    R_AGENTS=$W/repos_agents
    R_STORE=$W/store
    ;;
  *) echo "unknown round: $ROUND" >&2; exit 1 ;;
esac

[ -f "$IDS" ] || { echo "missing question ids: $IDS" >&2; exit 1; }
[ -d "$R_REPOS" ] || { echo "missing repository tree: $R_REPOS" >&2; exit 1; }

ARMS=${ARMS:-"claude_smem claude_none claude_agents codex_smem codex_none codex_agents dsh_smem dsh_none dsh_agents"}

OUTBASE=$ROOT/results/$ROUND
LOGDIR=$ROOT/results/logs/$ROUND
mkdir -p "$OUTBASE" "$LOGDIR"

echo "round=$ROUND  reps=$REPS  arms=$(echo "$ARMS" | wc -w)  ids=$(wc -l < "$IDS")"
echo "repos=$R_REPOS"
echo "store=$R_STORE"
echo "out=$OUTBASE"

for rep in $(seq 1 "$REPS"); do
  for arm in $ARMS; do
    H=${arm%%_*}; C=${arm##*_}
    # One directory per arm. The runner deliberately wipes every other file in
    # its output directory so an arm cannot read the previous arm's answers;
    # sharing one directory between arms therefore deletes the earlier results.
    OUT=$OUTBASE/rep$rep/$arm
    mkdir -p "$OUT"
    # The container runs as its own unprivileged user, so the directory has to
    # be writable by it; 0777 on a scratch results directory is the intent.
    chmod 777 "$OUT"
    [ -s "$OUT/${H}_${C}.jsonl" ] && { echo "skip $arm rep$rep (already done)"; continue; }
    # Logs live outside the results directory on purpose: the runner wipes every
    # other file in its output directory so one arm cannot read another's
    # answers, and a log sitting there makes it fail with EACCES.
    LOG=$LOGDIR/rep${rep}_${arm}.log
    echo "--- $(date +%H:%M:%S) $arm rep$rep"
    REPOS="$R_REPOS" REPOS_AGENTS="$R_AGENTS" STORE="$R_STORE" OUT="$OUT" \
      IDS_MOUNT="$(dirname "$IDS")" QUESTIONS="$QUESTIONS" \
      "$HERE/run_arm.sh" "$H" "$C" --ids "ids/$(basename "$IDS")" \
      > "$LOG" 2>&1 || echo "FAILED $arm rep$rep (see $LOG)"
  done
done

echo "done: $OUTBASE"
