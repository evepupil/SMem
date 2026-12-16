#!/bin/sh
# Make the shared repository snapshots read-only for the agent, and prove they
# were not modified between arms.
#
# Why: both arms run against the same /home/agent/bench/thin/<repo> tree, and
# that tree is writable by the agent. Per-question cleanup wipes session caches
# but does not rewrite the repositories, so in principle one arm could leave a
# note behind for the other to find. The audit cleared such residue before the
# run, but could not detect a write that happened mid-run.
#
# Usage:
#   repo_guard.sh seal    # chmod -R a-w, then record a manifest
#   repo_guard.sh verify  # compare against the recorded manifest
#   repo_guard.sh open    # chmod -R u+w (restore write access for setup)
#
# Reads SMEM_EVAL_BASE (default /home/agent/bench).

set -e
BASE="${SMEM_EVAL_BASE:-/home/agent/bench}"
THIN="$BASE/thin"
MANIFEST="$THIN.sha256"

case "${1:-}" in
  seal)
    chmod -R a-w "$THIN"
    find "$THIN" -type f -exec sha256sum {} + 2>/dev/null | sort > "$MANIFEST"
    echo "sealed $(wc -l < "$MANIFEST") files; manifest: $MANIFEST"
    ;;
  verify)
    find "$THIN" -type f -exec sha256sum {} + 2>/dev/null | sort > "$MANIFEST.now"
    if cmp -s "$MANIFEST" "$MANIFEST.now"; then
      echo "clean: no file added, removed or modified"
      rm -f "$MANIFEST.now"
      exit 0
    else
      echo "CHANGED: the repository tree differs from the sealed manifest" >&2
      diff "$MANIFEST" "$MANIFEST.now" | head -20 >&2
      exit 1
    fi
    ;;
  open)
    chmod -R u+w "$THIN"
    echo "write access restored"
    ;;
  *)
    echo "usage: $0 {seal|verify|open}" >&2
    exit 2
    ;;
esac
