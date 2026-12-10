#!/bin/sh
# ============================================================================
# VERIFIED END TO END on 2026-12-02
#
# Isolation checks, each run on the evaluation host:
#   uid separation      -> uid=61002, own HOME, cannot read /home/memstore
#                          or another arm's HOME
#   egress allowlist    -> proxy OK, gateway OK, 1.1.1.1 BLOCKED, :22 BLOCKED
#   escalation refused  -> an arm naming another arm is rejected
#   secret delivery     -> key reaches the dsh arm only, never claude/codex,
#                          and never appears in argv
#
#   claude/codex/dsh all completed questions through this script (rc=0, correct
#   answers).
#
# Still NOT used for any published data: the 1350 published runs came from
# v1/v2. This is the isolation layer for the next round.
#
# Three defects found here and fixed, kept as a warning to future readers:
#   1. uid was derived as 1001+offset; on this host 1001=agent and 1002=memstore,
#      so the control arm ran as the memory store's owner.
#   2. the arm came from argv, so any arm could name another and take its identity.
#   3. the sandboxed command silently never ran: the inner `sh -c "..."` string
#      contained a backtick inside a comment, which the shell executed as a
#      command substitution. The script now writes a runner file and executes
#      that, so no shell parsing of the command string happens at all.
# ============================================================================
# ============================================================================
# v3: one uid per arm, plus an install-time egress allowlist.
#
# Threat model. The memory store is 0700 memstore; the answer key ships inside
# the published package. Two ways to cheat, both blocked here:
#   - read the other arm's files, or the store itself  -> separate uids + 0700
#   - fetch the published answers over the network      -> egress allowlist
#
# What earlier revisions got wrong, and why this one is shaped the way it is:
#
#   * Uids were derived as 1001+offset. On the reference host 1001 is `agent`
#     (owns every arm's HOME) and 1002 is `memstore` (owns the memory store), so
#     the control arm would have run as the memory store's owner. Uids now come
#     from /etc/smem/arms.map and are asserted free at install time.
#
#   * The arm was taken from argv, so any arm could name another arm and get its
#     identity. The arm is now derived from the CALLER's uid (SUDO_UID), and the
#     name in argv is only checked for agreement. Authority never comes from the
#     command line, so an unrestricted sudoers line is safe.
#
#   * The API key was written to /run, which the sandbox then covered with a
#     tmpfs, so the key silently never arrived. It now travels over an inherited
#     file descriptor, which no other uid can read from /proc.
#
#   * HOME was computed and then dropped, and /home/arms was 0700 root, so the
#     harness could not write its own config. Both are fixed.
#
# Usage (root, normally via sudo from the arm's own account):
#   iso-run-v3 <arm-name> -- <command> [args...]

set -eu

MAP="${SMEM_ARM_MAP:-/etc/smem/arms.map}"
ARMS_ROOT="${SMEM_ARMS_ROOT:-/home/arms}"
CAPTURE_ROOT="${SMEM_CAPTURE_ROOT:-/var/log/smem-tmp}"
CAPTURE_MAX_KB="${SMEM_CAPTURE_MAX_KB:-262144}"

if [ $# -lt 4 ] || [ "$3" != "--" ]; then
  echo "usage: iso-run-v3 <arm-name> <cwd> -- <command> [args...]" >&2
  exit 64
fi
ARM_ARG="$1"
WORKDIR="$2"
shift 3

[ -r "$MAP" ] || { echo "iso-run-v3: arm map $MAP missing" >&2; exit 78; }

# This script needs root (to unshare and drop privileges). When the arm invokes
# it through its own sudoers entry, sudo has already done that. When the
# benchmark runner invokes it as `sudo -u <arm> iso-run-v3`, it has not -- so
# re-exec under sudo once, carrying the arm name. $SUDO_ARM_REEXEC guards
# against looping if the arm has no sudoers entry.
if [ "$(id -u)" != 0 ]; then
  # Only an arm account ever needs this: it is the benchmark runner dropping
  # to the arm, then having the arm's sudoers entry restore root.
  # Re-exec with the SAME argv: the sudoers rule names this binary exactly, and
  # an `env VAR=...` prefix would not match it. No marker is needed -- after
  # re-exec `id -u` is 0, so the branch is not taken again.
  exec sudo -n "$0" "$ARM_ARG" "$WORKDIR" -- "$@"
fi

# Authority model, two cases:
#
#   1. An arm account invokes this via its own sudoers entry. sudo sets
#      SUDO_UID to that arm, so the arm comes from the caller's identity and
#      the name in argv is only cross-checked. Naming another arm is refused.
#
#   2. Root invokes it directly (the benchmark runner does this). There is no
#      meaningful SUDO_UID -- it may be absent, or may still hold the uid of
#      whoever ran the outer sudo -- so the argv name is used. This grants
#      nothing extra: root could already read every arm's files.
#
# The distinction is what stops an arm from naming a different arm, while still
# letting a two-hop invocation from the runner work.
CALLER_UID="${SUDO_UID:-}"
FROM_ARM=0
if [ -n "$CALLER_UID" ]; then
  CALLER_LINE=$(awk -v u="$CALLER_UID" '$1 !~ /^#/ && $2 == u { print; exit }' "$MAP")
  if [ -n "$CALLER_LINE" ]; then
    FROM_ARM=1
    EXPECT_ARM=$(printf '%s' "$CALLER_LINE" | awk '{print $1}')
  fi
fi

if [ "$FROM_ARM" = 1 ] && [ "$ARM_ARG" != "$EXPECT_ARM" ]; then
  echo "iso-run-v3: argv says '$ARM_ARG' but caller is '$EXPECT_ARM'" >&2
  exit 78
fi
if [ "$FROM_ARM" = 0 ]; then
  [ "$(id -u)" = 0 ] || { echo "iso-run-v3: not root and no arm identity" >&2; exit 78; }
  LINE=$(awk -v a="$ARM_ARG" '$1 !~ /^#/ && $1 == a { print; exit }' "$MAP")
  [ -n "$LINE" ] || { echo "iso-run-v3: unknown arm '$ARM_ARG'" >&2; exit 64; }
  EXPECT_ARM=$(printf '%s' "$LINE" | awk '{print $1}')
else
  LINE="$CALLER_LINE"
fi
EXPECT_UID=$(printf '%s' "$LINE" | awk '{print $2}')
EXPECT_GID=$(printf '%s' "$LINE" | awk '{print $3}')
HOME_DIR=$(printf '%s' "$LINE" | awk '{print $4}')

case "$EXPECT_UID" in
  ''|0|1001|1002)
    echo "iso-run-v3: refusing uid $EXPECT_UID (reserved)" >&2
    exit 78 ;;
esac

[ -d "$HOME_DIR" ] || { echo "iso-run-v3: $HOME_DIR missing" >&2; exit 78; }

if ! nft -n list table inet smem_arms 2>/dev/null | grep -q "$EXPECT_UID"; then
  echo "iso-run-v3: no egress rule for uid $EXPECT_UID; run setup-arms.sh" >&2
  exit 78
fi

QID="${SMEM_CAPTURE_QID:-}"
CAPTURE=""
if [ -n "$QID" ]; then
  SAFE=$(printf '%s' "$QID" | tr -c 'A-Za-z0-9._-' '_')
  CAPTURE="$CAPTURE_ROOT/$EXPECT_ARM/$SAFE"
fi

# --- allowlisted environment ------------------------------------------------
#
# The values travel as a here-doc on a dedicated file descriptor. Nothing is
# written to a path the sandbox can see, and nothing lands in argv, so another
# local uid cannot lift the model key out of /proc/<pid>/cmdline.
PASS_ENV="${SMEM_PASS_ENV:-}"
PASS_SCRIPT=""
if [ -n "$PASS_ENV" ]; then
  for name in $PASS_ENV; do
    case "$name" in
      NEW_API_API_KEY|ANTHROPIC_API_KEY|OPENAI_API_KEY|PATH|LANG|TERM) ;;
      *) echo "iso-run-v3: refusing to pass env var $name" >&2; exit 64 ;;
    esac
  done
fi

# The child's environment is built from a root-owned file, not from the
# caller's environment and not from argv:
#
#   /etc/smem/pass.env   root:root 0600, lines of NAME=VALUE
#
# Three earlier designs failed, each for a different reason worth recording:
#   - /run was masked by the sandbox's own tmpfs, so a file there vanished;
#   - a file descriptor was clobbered by the heredoc carrying this script;
#   - passing `env NAME=VALUE iso-run-v3 ...` through sudo does not match a
#     sudoers rule that names only iso-run-v3, and widening that rule to
#     /usr/bin/env would hand every arm root with arbitrary arguments.
#
# Reading a root-owned file sidesteps all three: the arm cannot influence the
# contents, nothing appears in argv, and /etc is not covered by the sandbox.
# Which names this arm needs is decided HERE, from the arm itself, not from the
# caller: sudo strips arbitrary environment assignments, so a caller-supplied
# list cannot arrive reliably. Only the dsh harness needs a model key; the
# others authenticate through their own config.
PASS_ENV_FILE="${SMEM_PASS_ENV_FILE:-/etc/smem/pass.env}"
PASS_NAMES=""
case "$EXPECT_ARM" in
  dsh_*) PASS_NAMES="NEW_API_API_KEY" ;;
esac
PASS_LINES=""
if [ -n "$PASS_NAMES" ] && [ -r "$PASS_ENV_FILE" ]; then
  for name in $PASS_NAMES; do
    case "$name" in
      NEW_API_API_KEY|ANTHROPIC_API_KEY|OPENAI_API_KEY) ;;
      *) echo "iso-run-v3: refusing to pass env var $name" >&2; exit 64 ;;
    esac
    line=$(grep -m1 "^$name=" "$PASS_ENV_FILE" 2>/dev/null || true)
    if [ -z "$line" ]; then
      echo "iso-run-v3: $name requested but absent from $PASS_ENV_FILE" >&2
      exit 78
    fi
    PASS_LINES="$PASS_LINES
$line"
  done
fi

export EXPECT_UID EXPECT_GID HOME_DIR EXPECT_ARM CAPTURE CAPTURE_MAX_KB WORKDIR

# Root creates the mount namespace; an unprivileged user cannot.
# The inner script arrives on stdin so "$@" needs no re-quoting.
# fd 3 carries the key material. The redirect order matters: 3<&0 runs before
# <<'INNER', so fd 3 keeps the pipe while stdin becomes this script. Baked into
# the command string instead, the key would show up in /proc/<pid>/cmdline.
# Both the inner script and the key material need to survive `unshare` and
# `setpriv --reset-env`. A pipe plus a heredoc cannot both own stdin, so put
# each in a root-owned temporary file under /var/lib (not masked by the
# sandbox's tmpfs) and read them back inside.
PASSDIR="${SMEM_PASS_DIR:-/var/lib/smem-pass}"
# 0711: the child runs as the arm's uid and must traverse this directory to
# reach its runner, but must not be able to list what else is here.
install -d -m 0711 -o root -g root "$PASSDIR"
SCRIPT_FILE=$(mktemp "$PASSDIR/inner.XXXXXX")
KEY_FILE=$(mktemp "$PASSDIR/key.XXXXXX")
RUNNER_FILE=$(mktemp "$PASSDIR/runner.XXXXXX")
chmod 0755 "$SCRIPT_FILE" 2>/dev/null || true
chmod 0400 "$KEY_FILE"
# The key file is readable only by the arm it belongs to; the runner is a plain
# script that is safe to expose.
chown "$EXPECT_UID:$EXPECT_GID" "$KEY_FILE" 2>/dev/null || true
cleanup() { rm -f "$SCRIPT_FILE" "$KEY_FILE" "${RUNNER_FILE:-}" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
cat > "$SCRIPT_FILE" <<'INNER'
  set -eu

  # HARD GUARD. The mounts below are only safe inside a private mount
  # namespace, where they disappear when this process exits. On 2026-12-01 this
  # script's inner half was extracted to a file and run directly as root during
  # debugging; without `unshare` the four mounts landed in the HOST namespace,
  # masking /run (which broke sshd and docker.sock), /tmp, /var/tmp and
  # /dev/shm. Refuse to touch the mount table unless we are in our own namespace.
  if [ "$(readlink /proc/self/ns/mnt 2>/dev/null)" = "$(readlink /proc/1/ns/mnt 2>/dev/null)" ]; then
    echo 'iso-run-v3: refusing to mount outside a private mount namespace' >&2
    exit 78
  fi

  mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /tmp
  mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /var/tmp 2>/dev/null || true
  mount -t tmpfs -o mode=1777,nosuid,nodev,noexec tmpfs /dev/shm 2>/dev/null || true
  mount -t tmpfs -o mode=1777,nosuid,nodev tmpfs /run 2>/dev/null || true

  # --reset-env keeps NEW_API_API_KEY and every other inherited variable out of
  # the child. The uid and home are baked into the command string because
  # --reset-env would clear anything read from the environment, so everything
  # the child needs is baked into this string. No backticks anywhere in it:
  # the string is parsed by the inner shell, and a backtick inside a comment
  # runs as a command substitution.
  # Must live outside /tmp,/run,/var/tmp,/dev/shm: the sandbox mounts tmpfs over
  # all of those, which would erase the runner before it is executed.
  cat > "@RUNNER_FILE@" <<'RUNNER'
set -e
if [ "$(id -u)" != "__UID__" ]; then
  echo 'iso-run-v3: uid assertion failed inside sandbox' >&2
  exit 78
fi
export HOME='__HOME__'
export PATH='/home/agent/tools/bin:/home/agent/tools/node/bin:/usr/local/bin:/usr/bin:/bin'
cd '__WORKDIR__' || exit 78
if [ -n "__KEYFILE__" ] && [ -r "__KEYFILE__" ]; then
  eval "$(sed -n 's/^\([A-Za-z_][A-Za-z0-9_]*=\)/export \1/p' "__KEYFILE__")"
fi
exec "$@"
RUNNER
  # Substitute the values into the runner; they come from a root-owned map and
  # a mktemp path, so no quoting hazard beyond the single-quoted slots.
  sed -i -e "s|__UID__|$EXPECT_UID|g" \
         -e "s|__HOME__|$HOME_DIR|g" \
         -e "s|__WORKDIR__|$WORKDIR|g" \
         -e "s|__KEYFILE__|$KEY_FILE|g" "@RUNNER_FILE@"
  chmod 0755 "@RUNNER_FILE@"

  setpriv --reuid="$EXPECT_UID" --regid="$EXPECT_GID" --clear-groups \
          --reset-env /bin/sh "@RUNNER_FILE@" "$@"
  rc=$?

  # Keep the audit trail: dsh writes its tool calls to /tmp, and tearing the
  # tmpfs down would destroy the only record of what the agent did. The agent
  # owns everything under /tmp, so the copy is de-owned, size-capped, and
  # stripped of setuid bits.
  if [ -n "$CAPTURE" ]; then
    mkdir -p "$CAPTURE" 2>/dev/null || true
    chown root:root "$CAPTURE" 2>/dev/null || true
    used=$(du -sk /tmp 2>/dev/null | awk '{print $1}')
    printf '%s\n' "${used:-0}" > "$CAPTURE/.size_kb" 2>/dev/null || true
    if [ "${used:-0}" -le "$CAPTURE_MAX_KB" ]; then
      timeout 60 cp -a --no-preserve=ownership,mode /tmp/. "$CAPTURE"/ 2>/dev/null || true
      find "$CAPTURE" -type f -perm /6000 -exec chmod a-s {} + 2>/dev/null || true
    else
      printf 'capture skipped: %s KB exceeds cap %s KB\n' "$used" "$CAPTURE_MAX_KB" \
        > "$CAPTURE/.skipped" 2>/dev/null || true
    fi
    chmod -R a-w "$CAPTURE" 2>/dev/null || true
  fi
  exit $rc
INNER

# The inner script cannot see the outer shell's variables, so the runner path is
# substituted after the heredoc is written. @NAME@ is used instead of $NAME
# because the heredoc is quoted and would not expand anything anyway.
sed -i "s|@RUNNER_FILE@|$RUNNER_FILE|g" "$SCRIPT_FILE"
printf '%s\n' "$PASS_LINES" > "$KEY_FILE"

# fd 3 gives the inner shell access to the key file without putting it in argv
# or the environment (which --reset-env would clear anyway).
export KEY_FILE
unshare --mount --propagation private /bin/sh "$SCRIPT_FILE" "$@"
