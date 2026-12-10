#!/bin/bash
# Nine arms, ten blocks, all inside containers.
#
# Each arm gets its own results directory. That is not cosmetic: the runner
# wipes /eval/results before it starts, so that an arm cannot read what the
# previous arm answered. A shared directory would either lose the accumulated
# rows or hand them to the next arm.
#
# The nine arms of a block run concurrently. They then occupy the same wall
# clock window, which is the point of blocking: upstream latency drift cannot
# land on one arm. Measured on the published data, the no-memory arms are slow
# (median 142 s per question, 54 timeouts out of 150), so a serialized run takes
# about 30 hours while a blocked parallel one takes about 8.
#
#   ./docker/chain_blocks.sh [block ...]
set -u

ROOT=${EVAL_ROOT:?set EVAL_ROOT to the evaluation bench directory}
IMAGE=${IMAGE:-smem-eval:1.0}
OUT=${OUT:-$ROOT/results}
WORK=${WORK:-$ROOT/work}
BLOCKS=${BLOCKS:-$ROOT/blocks}
REPOS=${REPOS:-/home/agent/bench/thin}
REPOS_AGENTS=${REPOS_AGENTS:-/home/agent/bench/thin_agents}
GLOBALS=${GLOBALS:-/home/agent/bench/globals}
GLOBALS_AGENTS=${GLOBALS_AGENTS:-/home/agent/bench/globals_agents}
MEM=${MEM:-/home/memstore/smem-bin}
STORE_RO=${STORE_RO:-$ROOT/store_ro}
EMPTY_RO=${EMPTY_RO:-$ROOT/empty_ro}
APIKEY_FILE=${APIKEY_FILE:-/home/agent/.config/claude-code/newapi.token}

# Same caps the published run used, so the two datasets are comparable. A
# tighter cap would manufacture failures in the arms that need memory.
timeout_for() {
  case "$1" in
    claude) echo 420 ;;
    codex)  echo 540 ;;
    dsh)    echo 360 ;;
  esac
}

# Overridable so a partial replication (e.g. one harness at a larger corpus
# size) can reuse this scheduler instead of growing a second one.
ARMS=${ARMS:-"claude_smem claude_none claude_agents codex_smem codex_none codex_agents dsh_smem dsh_none dsh_agents"}
mkdir -p "$OUT" "$WORK"

KEY=$(sudo cat "$APIKEY_FILE" | tr -d '\n ')
[ -n "$KEY" ] || { echo "no API key" >&2; exit 1; }

run_arm() {  # block arm
  local blk=$1 arm=$2 h c tmo
  h=${arm%%_*}; c=${arm#*_}
  tmo=$(timeout_for "$h")
  local wd="$WORK/$arm"
  sudo rm -rf "$wd"; mkdir -p "$wd"; chmod 0777 "$wd"

  # The runner comes from the image, not a bind mount: a mounted copy is owned
  # by the host user and the container user cannot read it (EACCES).
  local M=( -v "${QUESTIONS:-$ROOT/data/questions.json}:/eval/questions.json:ro"
            -v "$BLOCKS:/eval/blocks:ro"
            -v "$REPOS:/eval/repos:ro"
            -v "$MEM:/eval/bin/mem:ro"
            -v "$wd:/eval/results" )
  local E=( -e ANTHROPIC_API_KEY="$KEY" -e ANTHROPIC_BASE_URL=http://127.0.0.1:18081
            -e NEW_API_API_KEY="$KEY"
            -e OPENAI_API_KEY="$KEY" -e CODEX_BASE_URL=http://127.0.0.1:18080/v1
            -e CODEX_MODEL="${CODEX_MODEL:-deepseek-v4.1-flash}" )

  # Global questions have no repository of their own; every arm needs its
  # globals tree mounted or the runner dies on a missing directory.
  # Every condition receives a store. Only the memory arm receives the one with
  # notes in it; the other two receive an empty store, so their tool answers
  # "nothing here" rather than failing -- which is what the published run did.
  case "$c" in
    smem)   M+=( -v "$STORE_RO:/store:ro" -v "$GLOBALS:/eval/globals:ro" ) ;;
    none)   M+=( -v "$EMPTY_RO:/store:ro" -v "$GLOBALS:/eval/globals:ro" ) ;;
    agents) M+=( -v "$EMPTY_RO:/store:ro"
                 -v "$REPOS_AGENTS:/eval/repos_agents:ro"
                 -v "$GLOBALS_AGENTS:/eval/globals_agents:ro" ) ;;
  esac
  if [ "$h" = dsh ]; then M+=( -v /home/agent/.dsh:/dshsrc:ro ); fi

  sudo docker run --rm --network host --cap-drop ALL \
    --security-opt no-new-privileges \
    "${E[@]}" "${M[@]}" "$IMAGE" \
      --harness "$h" --cond "$c" --ids-file "/eval/blocks/block$blk.txt" \
      --timeout "$tmo" --out /eval/results/o.jsonl >/dev/null 2>&1
  local rc=$?
  cat "$wd/o.jsonl" >> "$OUT/$arm.jsonl" 2>/dev/null
  echo "  $(date +%H:%M:%S) $blk $arm rc=$rc rows=$(wc -l < "$OUT/$arm.jsonl" 2>/dev/null || echo 0)"
}

if [ "$#" -gt 0 ]; then BLK_LIST=("$@"); else BLK_LIST=(00 01 02 03 04 05 06 07 08 09); fi

for blk in "${BLK_LIST[@]}"; do
  echo "=== block $blk $(date +%H:%M:%S)"
  for arm in $ARMS; do run_arm "$blk" "$arm" & done
  wait
done
echo "=== DONE $(date +%H:%M:%S)"
