#!/bin/bash
# Does retrieval still win once the documentation no longer fits in a context?
#
# The 144-document round saturated: AGENTS.md (275 KB, ~70k tokens) fits, so
# stuffing every document into the instruction file scored 100% and retrieval
# scored 99.2%. That round can say "memory beats no memory" but cannot say
# anything about SMem versus an instruction file.
#
# This raises the per-repository budget to 2 MB. Same 42 questions, same harness,
# same grading; only the corpus size changes. Facebook's AGENTS.md becomes
# 2.1 MB (~530k tokens), which no 200k window holds in one pass.
#
# Expect it to be slow and expensive. That is the point: the question is what
# each delivery method costs when the corpus outgrows the window.
#
#   ./code/run_big_corpus.sh <work-dir> [reps]
#
# Prerequisites, all produced by prepare_real_round.sh with DOC_BUDGET_KB=2000:
#   <work-dir>/store            memory store with the large corpus
#   <work-dir>/store-agents     AGENTS.md / CLAUDE.md with the same content
#   <work-dir>/repos_nodocs     repository tree with every document removed
#   <work-dir>/repos_nodocs_agents  the same tree plus the instruction files
#   <work-dir>/ids/ids.txt      the question ids
set -u

WORK=${1:?usage: run_big_corpus.sh <work-dir> [reps] [round-name]}
REPS=${2:-3}
ROUND=${3:-big}

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)
# Results land in results/<round>/; the shuffled-order round reuses this script
# with a different name so the two are never confused.
BASE=$ROOT/results/$ROUND
LOGS=$ROOT/results/logs/$ROUND
mkdir -p "$BASE" "$LOGS"

for rep in $(seq 1 "$REPS"); do
  for arm in smem none agents; do
    out=$BASE/rep$rep/claude_$arm
    mkdir -p "$out"
    chmod 777 "$out"
    echo "--- $(date +%H:%M:%S) rep$rep $arm"
    REPOS=$WORK/repos_nodocs \
    REPOS_AGENTS=$WORK/repos_nodocs_agents \
    STORE=$WORK/store \
    STORE_RO=$WORK/.store_ro \
    EMPTY_STORE=${EMPTY_STORE:?set EMPTY_STORE} \
    MEM=${MEM:?set MEM to the smem binary} \
    GLOBALS=${GLOBALS:-/home/agent/bench/globals} \
    OUT=$out \
    IDS_MOUNT=$WORK/ids \
    QUESTIONS=$ROOT/data/real2/questions.json \
    IMAGE=${IMAGE:-smem-eval:1.0} \
    MODEL_BASE=${MODEL_BASE:-http://host.docker.internal:18082} \
    ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY:-} \
    EXTRA_MOUNTS="-v $ROOT/docker/run_container.py:/eval/run_container.py:ro" \
      bash "$ROOT/docker/run_arm.sh" claude "$arm" --ids ids/ids.txt \
      > "$LOGS/rep${rep}_${arm}.log" 2>&1
  done
done
echo done
