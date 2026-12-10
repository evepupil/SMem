#!/bin/bash
# Interleaved rerun: split the 150 questions into blocks and run all six arms on
# every block before moving to the next one.
#
# Why blocks, not one arm at a time: the previous run finished all memory arms
# by 18:03 and the control arms ran until 23:18. If upstream latency drifts
# during the evening, that drift lands entirely on the control arms. With
# blocks, every arm gets one slot per block, so drift is shared.
#
# Why shards inside an arm: a single sequential process per arm needs ~11 h per
# block once the control arms start hitting the 600 s cap. Sharding each block
# brings a block down to roughly 40 min.
#
# Why the arms stay sequential inside a block: the memory wrapper is a single
# global file bound to one store, and sudoers cannot bind it per calling arm.
# Two arms running at once would fight over that file, and letting an arm pick
# its own wrapper would let the control arm read the real store.

set -u
BENCH=${SMEM_EVAL_BENCH:?set SMEM_EVAL_BENCH}
OUT=$BENCH/results6
IDS=$BENCH/blocks
LOG=$BENCH/chain_interleaved.log
BLOCK_SIZE=${BLOCK_SIZE:-15}
SHARDS=${SHARDS:-10}
TIMEOUT=${TIMEOUT:-600}

mkdir -p "$OUT" "$IDS" "$OUT/.shards"

python3 - "$BLOCK_SIZE" "$IDS" <<'PY'
import json, sys, os
size = int(sys.argv[1]); outdir = sys.argv[2]
qs = json.load(open('/home/agent/bench/questions.json'))
ids = [q['id'] for q in qs]
n = 0
for i in range(0, len(ids), size):
    block = ids[i:i+size]
    with open(os.path.join(outdir, 'block%02d.txt' % (i // size)), 'w') as f:
        f.write('\n'.join(block) + '\n')
    n += 1
print('blocks: %d, size: %d' % (n, size))
PY

ARMS="claude_smem claude_none codex_smem codex_none dsh_smem dsh_none"

for blk in "$IDS"/block*.txt; do
  name=$(basename "$blk" .txt)

  # Resume support: skip a block only if every arm already holds all its ids.
  if python3 - "$blk" "$OUT" <<'PY'
import json, os, sys
blk, out = sys.argv[1], sys.argv[2]
ids = {l.strip() for l in open(blk) if l.strip()}
arms = ['claude_smem','claude_none','codex_smem','codex_none','dsh_smem','dsh_none']
for a in arms:
    p = os.path.join(out, 'h_%s.jsonl' % a)
    have = set()
    if os.path.exists(p):
        for line in open(p):
            try: have.add(json.loads(line)['id'])
            except Exception: pass
    if not ids <= have:
        sys.exit(1)
sys.exit(0)
PY
  then
    echo "=== $(date +%H:%M:%S) block $name already complete, skipping" | tee -a "$LOG"
    continue
  fi

  echo "=== $(date +%H:%M:%S) block $name start" | tee -a "$LOG"

  for arm in $ARMS; do
    h=${arm%_*}; cond=${arm#*_}
    if [ "$cond" = smem ]; then STORE=/home/memstore/store; else STORE=/home/memstore/empty; fi

    # Bind the wrapper for this arm, then assert the binding took effect.
    sudo sed "s|__STORE__|$STORE|" "$BENCH/wrap.sh" | sudo tee /usr/local/bin/smem-run >/dev/null
    sudo chown root:memstore /usr/local/bin/smem-run
    sudo chmod 750 /usr/local/bin/smem-run
    sudo grep -q "$STORE" /usr/local/bin/smem-run || { echo "ABORT: bind failed for $arm"; exit 1; }

    start=$(date +%s)
    rm -f "$OUT/.shards/${arm}_"*.jsonl
    pids=""
    for s in $(seq 1 "$SHARDS"); do
      awk -v s="$s" -v n="$SHARDS" 'NR % n == s % n' "$blk" > "$OUT/.shards/${arm}_$s.ids"
      if [ ! -s "$OUT/.shards/${arm}_$s.ids" ]; then continue; fi
      SMEM_EVAL_BASE=/home/agent/bench \
      SMEM_EVAL_SECRET=/root/bench-secret \
      SMEM_EVAL_STORE=/home/memstore/store \
      SMEM_EVAL_EMPTY=/home/memstore/empty \
      SMEM_EVAL_AUDIT=$HOME/bench/audit \
        timeout 7200 python3 "$BENCH/run_v5.py" --h "$h" --cond "$cond" \
          --ids-file "$OUT/.shards/${arm}_$s.ids" \
          --out "$OUT/.shards/${arm}_$s.jsonl" --timeout "$TIMEOUT" \
          >> "$LOG" 2>&1 &
      pids="$pids $!"
    done

    bad=0
    for p in $pids; do wait "$p" || bad=$((bad+1)); done

    cat "$OUT/.shards/${arm}_"*.jsonl >> "$OUT/h_$arm.jsonl" 2>/dev/null
    rm -f "$OUT/.shards/${arm}_"*
    echo "  $(date +%H:%M:%S) $arm shards_bad=$bad rows=$(wc -l < "$OUT/h_$arm.jsonl" 2>/dev/null || echo 0) took=$(( $(date +%s) - start ))s" | tee -a "$LOG"
    if [ "$bad" -ne 0 ]; then
      echo "ABORT: $arm had $bad failing shard(s) in $name" | tee -a "$LOG"
      exit 1
    fi
  done

  SMEM_EVAL_BASE=/home/agent/bench sudo /usr/local/bin/repo-guard verify >> "$LOG" 2>&1 \
    && echo "  repo tree: clean" | tee -a "$LOG" \
    || echo "  repo tree: CHANGED" | tee -a "$LOG"
done

echo "=== INTERLEAVED RUN FINISHED $(date +%H:%M:%S)" | tee -a "$LOG"
