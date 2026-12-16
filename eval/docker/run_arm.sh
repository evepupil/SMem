#!/bin/bash
# Run one arm inside the container.
#
# Nothing here touches the host outside the paths it explicitly writes to:
# no mounts, no nftables, no users, no sudoers. That is the entire reason this
# path exists -- the host-native runner had to do all of those things, and one
# debugging mistake with them took services down for seventeen hours.
#
#   ./docker/run_arm.sh claude smem             # first 5 questions
#   ./docker/run_arm.sh codex none --all        # all 150
#   ./docker/run_arm.sh dsh agents --ids blocks/block00.txt
set -euo pipefail

HARNESS=${1:?usage: run_arm.sh <claude|codex|dsh> <smem|none|agents> [--all|--n N|--ids FILE]}
COND=${2:?}
shift 2

ROOT=${EVAL_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}
IMAGE=${IMAGE:-smem-eval:1.0}
REPOS=${REPOS:-$ROOT/repos}
REPOS_AGENTS=${REPOS_AGENTS:-$ROOT/repos_agents}
MEM=${MEM:-$ROOT/bin/mem}
GLOBALS=${GLOBALS:-$ROOT/globals}
GLOBALS_AGENTS=${GLOBALS_AGENTS:-$ROOT/globals_agents}
STORE=${STORE:-$ROOT/store}
# The two control arms also get a store, just an empty one. Without it the memory
# CLI is absent in those arms and they crash instead of returning nothing, which
# changes what is being measured.
EMPTY_STORE=${EMPTY_STORE:-$ROOT/empty}
# The question set is per round: the main table has 150, the real-documentation
# round has 42. Hardcoding one path here made every non-main round unmountable.
QUESTIONS=${QUESTIONS:-$ROOT/data/questions.json}
OUT=${OUT:-$ROOT/results}
MODEL_BASE=${MODEL_BASE:-http://host.docker.internal:18081}
# Directory holding the question-id list, mounted read-only at /eval/ids.
IDS_MOUNT=${IDS_MOUNT:-}

mkdir -p "$OUT"
[ -d "$REPOS" ] || { echo "missing repository tree: $REPOS" >&2; exit 1; }
[ -x "$MEM" ]   || { echo "missing memory binary: $MEM" >&2; exit 1; }
[ -f "$QUESTIONS" ] || { echo "missing question set: $QUESTIONS" >&2; exit 1; }

# The store is 0700 and owned by whoever runs smem on this host, which is
# usually not the container user. Rather than loosen the real store, make a
# world-readable copy and mount that: the agent only ever needs to read it.
STORE_RO=${STORE_RO:-$ROOT/.store_ro}
if [ "$COND" = "smem" ] || [ "$COND" = "grep" ]; then
  [ -d "$STORE" ] || { echo "cond=$COND needs a store at $STORE" >&2; exit 1; }
  rm -rf "$STORE_RO"
  cp -a "$STORE" "$STORE_RO"
  chmod -R u+rwX,go+rX "$STORE_RO"
fi

ARGS=(--harness "$HARNESS" --cond "$COND" --out "/eval/results/${HARNESS}_${COND}.jsonl")
case "${1:-}" in
  --all) shift ;;
  --n)   ARGS+=(--n "$2"); shift 2 ;;
  --ids) ARGS+=(--ids-file "/eval/$2"); shift 2 ;;
  *)     ARGS+=(--n 5) ;;
esac

MOUNTS=(
  -v "$ROOT/code:/eval/code:ro"
  -v "$QUESTIONS:/eval/questions.json:ro"
  -v "$REPOS:/eval/repos:ro"
  -v "$OUT:/eval/results"
)
# The grep arm must not have the memory CLI: it exists to answer "how far does
# plain text search get you", and a reachable `mem` would quietly turn it into
# the smem arm. Every other arm keeps the binary.
if [ "$COND" != "grep" ]; then
  MOUNTS+=(-v "$MEM:/eval/bin/mem:ro")
fi
# Only the memory arm gets the store. The other two conditions must not be able
# to read it, and the runner refuses to start if it can.
if [ "$COND" = "smem" ] || [ "$COND" = "grep" ]; then
  MOUNTS+=(-v "$STORE_RO:/store:ro")
else
  mkdir -p "$EMPTY_STORE"
  MOUNTS+=(-v "$EMPTY_STORE:/store:ro")
fi
if [ -n "$IDS_MOUNT" ]; then
  MOUNTS+=(-v "$IDS_MOUNT:/eval/ids:ro")
fi
# dsh needs a profile directory; it writes into it, so the runner copies it into
# the container home instead of mounting read-only.
if [ "$HARNESS" = "dsh" ]; then
  DSH_SRC=${DSH_SRC:-/home/agent/.dsh}
  [ -d "$DSH_SRC" ] || { echo "dsh needs a profile at $DSH_SRC" >&2; exit 1; }
  MOUNTS+=(-v "$DSH_SRC:/dshsrc:ro")
fi

if [ "$COND" = "agents" ]; then
  MOUNTS+=(-v "$REPOS_AGENTS:/eval/repos_agents:ro" \
           -v "$GLOBALS_AGENTS:/eval/globals_agents:ro")
else
  MOUNTS+=(-v "$GLOBALS:/eval/globals:ro")
fi

# Bridge networking plus host.docker.internal: the proxy listens on the host and
# the container reaches it by name. --network host also works, but only if the
# proxy binds the container-visible interface; bridge is the portable choice and
# keeps the container in its own network namespace.
#
# EXTRA_MOUNTS lets a run override files inside the image without rebuilding it
# -- used to run a patched runner while the published image still carries the
# old one.
EXTRA=()
if [ -n "${EXTRA_MOUNTS:-}" ]; then
  # shellcheck disable=SC2206
  EXTRA=(${EXTRA_MOUNTS})
fi
# EXTRA_ENV passes extra `-e K=V` pairs, used to swap the model under test
# without editing the image.
EXTRAE=()
if [ -n "${EXTRA_ENV:-}" ]; then
  # shellcheck disable=SC2206
  EXTRAE=(${EXTRA_ENV})
fi

# Environment for the container, built as an array so no explanation ever has to
# sit inside a backslash-continued command -- a '#' there swallows the rest of
# the options and docker fails with a usage error.
#
#   -e NAME      copies the variable from this shell, keeping the secret out of
#                argv where `ps` on a shared machine can read it
#   CODEX_BASE_URL  codex ignores ANTHROPIC_BASE_URL/OPENAI_BASE_URL and reads
#                only this, defaulting to 127.0.0.1:18080 inside the container
#                where nothing listens -- it then hangs with no error at all
RUN_ENVS=(
  -e ANTHROPIC_BASE_URL="$MODEL_BASE"
  -e OPENAI_BASE_URL="$MODEL_BASE"
  -e CODEX_BASE_URL="$MODEL_BASE/v1"
  -e CODEX_WIRE_API="${CODEX_WIRE_API:-responses}"
  -e ANTHROPIC_API_KEY
  -e OPENAI_API_KEY
  -e NEW_API_API_KEY
)

# dsh's profile points its provider at 127.0.0.1:18081, which is only reachable
# from the host network namespace. Everything else uses bridge networking and
# reaches the proxy by the host.docker.internal name, which is the portable
# choice and keeps the container off the host's loopback.
NETARGS=(--add-host host.docker.internal:host-gateway)
if [ "$HARNESS" = "dsh" ]; then
  NETARGS=(--network host)
fi

exec docker run --rm -i \
  "${NETARGS[@]}" \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --pids-limit 512 \
  "${RUN_ENVS[@]}" \
  "${MOUNTS[@]}" "${EXTRA[@]}" "${EXTRAE[@]}" \
  "$IMAGE" "${ARGS[@]}"
