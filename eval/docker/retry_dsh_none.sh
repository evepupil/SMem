#!/bin/bash
# Retry the dsh control-arm questions that died on a session-file compression
# conflict. One question per container: the conflict came from repeated dsh
# invocations sharing a session root inside one container, so isolating each
# question removes the cause rather than papering over it.
set -u
ROOT=${EVAL_ROOT:?set EVAL_ROOT to the evaluation bench directory}
KEY=$(sudo cat /home/agent/.config/claude-code/newapi.token | tr -d '\n ')
OUT=$ROOT/results_retry
mkdir -p "$OUT"; chmod 777 "$OUT"

while read -r qid; do
  [ -z "$qid" ] && continue
  safe=$(echo "$qid" | tr '/:#' '___')
  printf '%s\n' "$qid" > /tmp/one.ids
  d=/tmp/rt_$safe
  sudo rm -rf "$d"; mkdir -p "$d"; chmod 777 "$d"
  sudo docker run --rm --network host --cap-drop ALL \
    --security-opt no-new-privileges \
    -e NEW_API_API_KEY="$KEY" \
    -v /home/agent/.dsh:/dshsrc:ro \
    -v "$ROOT/empty_ro:/store:ro" \
    -v /home/agent/bench/thin:/eval/repos:ro \
    -v /home/agent/bench/globals:/eval/globals:ro \
    -v /home/memstore/smem-bin:/eval/bin/mem:ro \
    -v /tmp/one.ids:/eval/one.ids:ro \
    -v "$d:/eval/results" \
    smem-eval:1.0 --harness dsh --cond none \
      --ids-file /eval/one.ids --timeout 360 --out /eval/results/o.jsonl \
    >/dev/null 2>&1
  cat "$d/o.jsonl" >> "$OUT/dsh_none.jsonl" 2>/dev/null
  echo "  $(date +%H:%M:%S) $qid rc=$(python3 -c "
import json,sys
try: print(json.loads(open('$d/o.jsonl').readline())['rc'])
except Exception: print('NA')")"
done < "$ROOT/dsh_retry.ids"
echo "=== DONE $(date +%H:%M:%S) rows=$(wc -l < "$OUT/dsh_none.jsonl" 2>/dev/null || echo 0)"
