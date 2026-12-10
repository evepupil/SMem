#!/bin/sh
# Run one harness invocation with a private, empty /tmp, /var/tmp and /dev/shm.
#
# v1 only covered /tmp and /var/tmp, which left two shared channels open:
#   - /dev/shm (POSIX shared memory, writable by every process)
#   - /run (system temp dirs)
# A worker could pass data between questions or between arms through either.
#
# v2 also snapshots the private /tmp before the namespace is torn down, so the
# audit trail survives. v1 made the machine secure but unauditable: dsh writes
# its tool calls to /tmp, and destroying the tmpfs destroyed the evidence.
#
# Root creates the mount namespace (unprivileged users cannot), then drops to
# the agent uid so harnesses still see a normal, non-root identity -- claude
# refuses --dangerously-skip-permissions when it thinks it is root.
#
# Usage:
#   SMEM_TMP_CAPTURE=/audit/cell/qid iso-run <command> [args...]
# SMEM_TMP_CAPTURE is optional; when set, /tmp is copied there after the run.

set -e

exec unshare --mount --propagation private /bin/sh -c '
  mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /tmp
  mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /var/tmp 2>/dev/null || true
  mount -t tmpfs -o mode=1777,nosuid,nodev,noexec tmpfs /dev/shm 2>/dev/null || true

  # /run is the third shared scratch space: systemd and many tools drop
  # per-user files there, and every process sees the same tree. Mounting a
  # tmpfs over it inside this namespace affects only this namespace, so the
  # host's /run is untouched. Verified: mount succeeds, container sees 0 files.
  mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /run 2>/dev/null || true

  setpriv --reuid=1001 --regid=1001 --clear-groups -- "$@"
  rc=$?

  # Copy what the run left in /tmp so the audit survives teardown. Best effort:
  # a failing copy must not change the run result.
  if [ -n "$SMEM_TMP_CAPTURE" ]; then
    mkdir -p "$SMEM_TMP_CAPTURE" 2>/dev/null || true
    cp -a /tmp/. "$SMEM_TMP_CAPTURE"/ 2>/dev/null || true
  fi
  exit $rc
' -- "$@"
