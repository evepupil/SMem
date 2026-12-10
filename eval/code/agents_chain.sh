#!/bin/bash
# Third condition: the same facts, but in a plain AGENTS.md / CLAUDE.md instead
# of in SMem.
#
# Why this arm exists: the published comparison shows SMem beats "no memory" by
# ~85 points, but that is a weak baseline -- nobody argues a repository has no
# conventions at all. The obvious alternative is to skip SMem and write the
# notes into the instruction file the harness already reads. If that performs
# the same, SMem's value is convenience, not accuracy; if it performs worse,
# SMem earns its keep on retrieval rather than on the notes being present.
#
# Layout: gen_agents_md.py rendered every project note plus every global note
# into <repo>/AGENTS.md and <repo>/CLAUDE.md. codex and dsh read the first,
# Claude Code reads the second, so neither harness gets a filename advantage.
# The file content is identical to what the memory arms can retrieve.
#
# Scheduling matches the interleaved run: all three harnesses finish a block
# before the next block starts, so upstream drift is shared.

set -u
BENCH=$HOME/bench
OUT=$BENCH/results_agents
IDS=$BENCH/blocks
LOG=$BENCH/chain_agents.log
BLOCK_SIZE=${BLOCK_SIZE:-15}
SHARDS=${SHARDS:-10}
TIMEOUT=${TIMEOUT:-600}

mkdir -p "$OUT" "$OUT/.shards"

# Global questions run with cwd=$BENCH/globals, not the bare bench root.
# Neither Claude Code nor codex loads AGENTS.md/CLAUDE.md outside a project it
# recognises, so a plain directory silently yields "no project instructions".
# This has to be a git repository for both harnesses to pick it up.
# The harness runs as `agent`, so this must live under the agent-visible tree;
# $BENCH itself is root/mison-owned and is not traversable from the sandbox.
GLOBALS=${SMEM_EVAL_GLOBAL_REPO:-/home/agent/bench/globals}
sudo install -d -m 0755 "$GLOBALS"
sudo cp /tmp/agents2/__global__/AGENTS.md /tmp/agents2/__global__/CLAUDE.md "$GLOBALS"/ 2>/dev/null || true
if [ ! -f "$GLOBALS/AGENTS.md" ]; then
  echo "ABORT: $GLOBALS/AGENTS.md missing; global items would be unmeasured" | tee -a "$LOG"
  exit 1
fi
if [ ! -d "$GLOBALS/.git" ]; then
  sudo git -C "$GLOBALS" init -q
  sudo git -C "$GLOBALS" add -A
  sudo git -C "$GLOBALS" -c user.email=eval@local -c user.name=eval commit -qm init
fi
sudo chown -R agent:agent "$GLOBALS"
# Verify the harness actually receives the instructions before spending hours.
HARNESS_PATH=/home/agent/tools/bin:/home/agent/tools/node/bin:/usr/local/bin:/usr/bin:/bin
VF=$(mktemp)
sudo -u agent env PATH="$HARNESS_PATH" HOME=/home/agent/cells/claude_agents \
  timeout 300 bash -c "cd $GLOBALS && claude -p 'Reply with the first three words of your project instructions. If none, reply NONE.' --output-format json --dangerously-skip-permissions" \
  > "$VF" 2>/dev/null || true
# Written to a file first: piping straight into `grep -q` closed the pipe as
# soon as the harness started writing and made this check fail spuriously.
if ! grep -q "Project instructions" "$VF"; then
  echo "ABORT: harness did not load the global instruction file ($VF)" | tee -a "$LOG"
  exit 1
fi
rm -f "$VF"
echo "=== $(date +%H:%M:%S) global instructions verified" | tee -a "$LOG"

ARMS="claude_agents codex_agents dsh_agents"

for blk in "$IDS"/block*.txt; do
  name=$(basename "$blk" .txt)

  if python3 - "$blk" "$OUT" <<'PY'
import json, os, sys
blk, out = sys.argv[1], sys.argv[2]
ids = {l.strip() for l in open(blk) if l.strip()}
for a in ['claude_agents','codex_agents','dsh_agents']:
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
    h=${arm%_*}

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
      SMEM_EVAL_AUDIT=$HOME/bench/audit_agents \
        timeout 7200 python3 "$BENCH/run_v6.py" --h "$h" --cond agents \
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
done

echo "=== AGENTS.MD RUN FINISHED $(date +%H:%M:%S)" | tee -a "$LOG"
