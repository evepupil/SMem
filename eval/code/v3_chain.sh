#!/bin/bash
# Full nine-arm interleaved round under v3 isolation.
#
# Nine arms = 3 harnesses x 3 conditions, all run on the same question blocks so
# upstream latency drift cannot concentrate in one arm.
set -u
BENCH=${SMEM_EVAL_BENCH:?set SMEM_EVAL_BENCH to the bench directory}
BASE=${SMEM_EVAL_BASE:-/home/agent/bench}
OUT=${SMEM_EVAL_OUT:-$BENCH/results_v3}
LOG=${SMEM_EVAL_LOG:-$BENCH/chain_v3.log}
BLOCK_SIZE=${SMEM_EVAL_BLOCK_SIZE:-15}
SHARDS=${SMEM_EVAL_SHARDS:-10}
TIMEOUT=${SMEM_EVAL_TIMEOUT:-600}

export SMEM_ARM_UIDS=1
export SMEM_EVAL_ISO=/usr/local/bin/iso-run-v3
export SMEM_EVAL_BASE=$BASE
export SMEM_EVAL_SECRET=/root/bench-secret
export SMEM_EVAL_STORE=/home/memstore/store
export SMEM_EVAL_EMPTY=/home/memstore/empty
export SMEM_EVAL_AUDIT=$BENCH/audit_v3
export SMEM_EVAL_THIN_AGENTS=$BASE/thin_agents
export SMEM_EVAL_GLOBAL_AGENTS=$BASE/globals_agents
export SMEM_EVAL_GLOBAL_REPO=$BASE/globals

ARMS="claude_smem claude_none claude_agents codex_smem codex_none codex_agents dsh_smem dsh_none dsh_agents"

mkdir -p "$OUT" "$OUT/.shards" "$SMEM_EVAL_AUDIT"
: > "$LOG"

# Fail before spending three hours if the sandbox cannot run a command at all.
if [ "$(sudo -n -u root /usr/local/bin/iso-run-v3 claude_none "$BASE/thin/ai_nanoid" -- /bin/echo ok 2>&1)" != "ok" ]; then
  echo "ABORT: v3 sandbox does not execute commands" | tee -a "$LOG"
  exit 1
fi
echo "=== $(date +%H:%M:%S) v3 sandbox verified" | tee -a "$LOG"

# The agents arms read a separate tree that carries the instruction files; the
# other six must not see them.
if [ "$(sudo find "$BASE/thin" -maxdepth 2 \( -name AGENTS.md -o -name CLAUDE.md \) | wc -l)" != "2" ]; then
  echo "ABORT: clean tree carries generated instruction files" | tee -a "$LOG"
  exit 1
fi
echo "=== $(date +%H:%M:%S) trees verified" | tee -a "$LOG"

for b in 00 01 02 03 04 05 06 07 08 09; do
  BF=$BENCH/blocks/block$b.txt
  [ -f "$BF" ] || { echo "missing $BF" | tee -a "$LOG"; exit 1; }
  echo "=== $(date +%H:%M:%S) block block$b start" | tee -a "$LOG"
  for arm in $ARMS; do
    h=${arm%%_*}
    c=${arm#*_}
    T0=$(date +%s)
    python3 "$BENCH/run_v6.py" --h "$h" --cond "$c" --ids-file "$BF" \
      --shards "$SHARDS" --out "$OUT/h_${arm}.jsonl" --timeout "$TIMEOUT" \
      >> "$LOG" 2>&1
    rc=$?
    n=$(wc -l < "$OUT/h_${arm}.jsonl" 2>/dev/null || echo 0)
    echo "  $(date +%H:%M:%S) $arm rc=$rc rows=$n took=$(( $(date +%s) - T0 ))s" | tee -a "$LOG"
  done
done
echo "=== V3 RUN FINISHED $(date +%H:%M:%S)" | tee -a "$LOG"
