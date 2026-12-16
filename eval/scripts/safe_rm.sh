#!/bin/bash
# Safe cleanup helper.
#
# The standard says destructive commands are denied by default and only run
# against a resource the operator has named explicitly. Plain `sudo rm -rf`
# cannot meet that bar: it resolves nothing, checks nothing, and runs.
#
# This refuses anything it was not told to delete by name:
#   - every target must resolve to an absolute path inside --root
#   - absolute paths must not be /, $HOME, the repo root, or a parent of --root
#   - every target must exist, and is listed with its size before anything moves
#   - deleting requires --confirm with the exact number of targets printed,
#     so a stale or fat-fingered invocation cannot silently no-op or over-run
#
# Default is a dry run.
#
#   scripts/safe_rm.sh --root $HOME/bench --target thin_nodocs --target agents_nodocs
#   scripts/safe_rm.sh --root $HOME/bench --target thin_nodocs --confirm 1
#
# Exit codes: 0 ok, 2 usage/refusal, 3 needs confirmation.

set -uo pipefail

ROOT=""
TARGETS=()
CONFIRM=""

while [ $# -gt 0 ]; do
  case "$1" in
    --root) ROOT="${2:-}"; shift 2 ;;
    --target) TARGETS+=("${2:-}"); shift 2 ;;
    --confirm) CONFIRM="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,25p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

[ -n "$ROOT" ] || { echo "ABORT: --root is required" >&2; exit 2; }
[ ${#TARGETS[@]} -gt 0 ] || { echo "ABORT: at least one --target is required" >&2; exit 2; }

ROOT_ABS=$(cd "$ROOT" 2>/dev/null && pwd -P) || { echo "ABORT: --root does not exist: $ROOT" >&2; exit 2; }
for forbidden in "/" "$HOME" "$(cd "$(dirname "$0")/.." && pwd -P)"; do
  [ "$ROOT_ABS" = "$forbidden" ] && { echo "ABORT: --root must not be $forbidden" >&2; exit 2; }
done

RESOLVED=()
for t in "${TARGETS[@]}"; do
  case "$t" in
    ""|.|..|/*) echo "ABORT: target must be a plain relative name, got '$t'" >&2; exit 2 ;;
  esac
  full="$ROOT_ABS/$t"
  [ -e "$full" ] || { echo "ABORT: target does not exist: $full" >&2; exit 2; }
  if [ -L "$full" ]; then
    # `rm -rf` unlinks a symlink without following it, so this is not a data
    # loss risk -- but deleting a path named in one tree while it points at
    # another is exactly the kind of surprise this guard exists to prevent.
    echo "ABORT: '$t' is a symlink; delete the link by hand if that is intended" >&2
    exit 2
  fi
  # Resolve through symlinks; the real path must still live under --root.
  real=$(cd "$(dirname "$full")" && pwd -P)/$(basename "$full")
  case "$real" in
    "$ROOT_ABS"/*) ;;
    *) echo "ABORT: '$t' resolves outside --root ($real)" >&2; exit 2 ;;
  esac
  RESOLVED+=("$real")
done

echo "root:    $ROOT_ABS"
echo "targets: ${#RESOLVED[@]}"
total=0
for p in "${RESOLVED[@]}"; do
  size=$(du -sk "$p" 2>/dev/null | awk '{print $1}')
  total=$((total + ${size:-0}))
  printf '  %-64s %8s KB\n' "$p" "$size"
done
echo "total:   $((total / 1024)) MB"

if [ -z "$CONFIRM" ]; then
  echo
  echo "DRY RUN. Re-run with --confirm ${#RESOLVED[@]} to delete the paths listed above."
  exit 3
fi

if [ "$CONFIRM" != "${#RESOLVED[@]}" ]; then
  echo "ABORT: --confirm $CONFIRM does not match the ${#RESOLVED[@]} targets listed" >&2
  exit 2
fi

for p in "${RESOLVED[@]}"; do
  rm -rf -- "$p" || { echo "FAILED: $p" >&2; exit 2; }
  echo "deleted $p"
done
