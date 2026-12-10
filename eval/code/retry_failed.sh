#!/usr/bin/env bash
# Re-run the questions an arm failed for infrastructure reasons.
#
# Not every non-zero exit means the system under test got it wrong. On this
# gateway some runs die as "upstream transport interrupted" or time out at the
# harness limit, and those rows carry no answer at all. Counting them as wrong
# measures the network, not the memory design.
#
# The rule is deliberately symmetric: every arm of every rep is retried the same
# way, failures are retried at most once, and the analysis reports both the raw
# and the retried numbers. Retrying only the arm that happens to look bad would
# be how a benchmark talks itself into a result.
#
#   retry_failed.sh <round-dir> <work-dir> <harness>
#
#   round-dir  e.g. results/real_x   (expects rep*/<harness>_<cond>/*.jsonl)
#   work-dir   the experiment work dir with store/, repos_nodocs/, ids/
#   harness    claude | codex | dsh
#
# Failed ids are written to <round-dir>/retry/<rep>_<cond>.txt and the retry
# output lands in <round-dir>/retry_out/<rep>_<cond>.jsonl, so the original rows
# stay untouched and both readings remain available.
set -u

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)

ROUND=${1:?round dir}
WORK=${2:?work dir}
HARNESS=${3:?harness}
IMAGE=${IMAGE:-smem-eval:1.0}
MODEL_BASE=${MODEL_BASE:-http://host.docker.internal:18082}

# docker treats a relative -v source as a named volume and refuses it, so every
# path handed to the runner has to be absolute.
ROUND=$(cd "$ROUND" && pwd)
WORK=$(cd "$WORK" && pwd)
RETRY=$ROUND/retry
OUTD=$ROUND/retry_out
mkdir -p "$RETRY" "$OUTD"

for f in "$ROUND"/rep*/*/*.jsonl; do
  [ -s "$f" ] || continue
  rep=$(echo "$f" | sed 's|.*/rep\([0-9]*\)/.*|\1|')
  arm=$(basename "$(dirname "$f")")
  arm_name=$arm
  ids=$RETRY/${rep}_${arm}.txt
  # A retry that already completed is not retried again: rewriting the same
  # items every invocation would make a long round pay for the same questions
  # twice and would hide which rows the retry actually fixed.
  python3 - "$f" "$ids" "$OUTD/$rep/$arm_name.jsonl" <<'PY'
import json, os, sys
src, dst, done_path = sys.argv[1], sys.argv[2], sys.argv[3]
already = set()
if os.path.exists(done_path):
    for line in open(done_path):
        r = json.loads(line)
        if str(r.get("rc")) == "0":
            already.add(r["id"])
bad = []
for line in open(src):
    r = json.loads(line)
    # rc == 0 means the harness completed; anything else is infrastructure.
    if str(r.get("rc")) != "0" and r["id"] not in already:
        bad.append(r["id"])
open(dst, "w").write("\n".join(bad) + ("\n" if bad else ""))
print("%s: %d to retry" % (dst, len(bad)))
PY
  [ -s "$ids" ] || continue

  # The runner takes one id list per invocation, so give it a directory holding
  # a file called ids.txt.
  d=$(mktemp -d)
  cp "$ids" "$d/ids.txt"
  chmod 755 "$d"; chmod 644 "$d/ids.txt"
  mkdir -p "$OUTD/$rep"; chmod 777 "$OUTD/$rep"
  # The runner wipes its output directory before writing, so two arms of the
  # same rep cannot share one: the second would delete the first's file. Each
  # retry gets its own directory and the result is copied out afterwards.
  STAGE=$OUTD/.stage_${rep}_${arm}
  rm -rf "$STAGE"; mkdir -p "$STAGE"; chmod 777 "$STAGE"

  o=$(echo "$arm" | sed "s|^${HARNESS}_||")
  echo "--- retry rep$rep $HARNESS $o"
  IDS_MOUNT=$d \
    STORE=$WORK/store STORE_RO=${STORE_RO:-$WORK/.store_ro} \
    EMPTY_STORE=${EMPTY_STORE:-$WORK/empty} \
    REPOS=$WORK/repos_nodocs REPOS_AGENTS=$WORK/repos_nodocs_agents \
    GLOBALS=${GLOBALS:-/home/agent/bench/globals} \
    GLOBALS_AGENTS=${GLOBALS_AGENTS:-/home/agent/bench/globals_agents} \
    OUT=$STAGE \
    QUESTIONS=${QUESTIONS:-$ROOT/data/real2/questions.json} \
    IMAGE=$IMAGE MODEL_BASE=$MODEL_BASE MEM=${MEM:-$ROOT/bin/mem} \
    bash "$ROOT/docker/run_arm.sh" "$HARNESS" "$o" --ids ids/ids.txt \
    >> "$OUTD/$rep/${HARNESS}_${o}.log" 2>&1 || echo "  runner failed, see log"
  for produced in "$STAGE"/*.jsonl; do
    [ -f "$produced" ] || continue
    # Merge into the per-arm file so an earlier successful retry survives a
    # later arm's run.
    cat "$produced" >> "$OUTD/$rep/$arm.jsonl"
  done
  rm -rf "$STAGE"
  rm -rf "$d"
done
