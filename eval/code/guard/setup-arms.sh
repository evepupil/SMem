#!/bin/sh
# Provision one unix account per benchmark arm, and install the egress filter.
# Run once as root on the evaluation host.
#
# Design notes, all learned the hard way:
#
#   * Uids come from arms.map and are asserted free. An earlier revision
#     hardcoded 1001+offset, which on the reference host maps claude_smem to
#     `agent` (owns every arm's HOME) and claude_none to `memstore` (owns the
#     memory store). The control arm could then read the notes it was meant to
#     be denied.
#   * Homes are rebuilt from a root-owned template with rsync --delete rather
#     than chown -R. The old cells/ directories still contained transcripts from
#     the shared-uid era; chown would have handed them to the new owners.
#   * The smem wrapper keeps its (memstore) grant. Giving it root would make the
#     store's 0700 boundary meaningless.
#   * Nftables rules are installed here, once, and never touched at run time. A
#     per-run create/delete meant one arm's startup wiped another's filter.

set -eu

MAP="${SMEM_ARM_MAP:-/etc/smem/arms.map}"
STOREMAP="${SMEM_STORE_MAP:-/etc/smem/store.map}"
: > "$STOREMAP.tmp" 2>/dev/null || true
TEMPLATE="${SMEM_ARM_TEMPLATE:-/etc/smem/template}"
GATEWAY="${SMEM_GATEWAY_IP:-127.0.0.1}"
GATEWAY_PORT="${SMEM_GATEWAY_PORT:-3000}"
PROXY_PORT="${SMEM_PROXY_PORT:-18081}"

[ -r "$MAP" ] || { echo "setup-arms: $MAP missing" >&2; exit 78; }

install -d -m 0755 /etc/smem
# 0711: every arm must traverse /home/arms to reach its own 0700 home, but
# must not be able to list its siblings. 0700 root here (the previous value)
# made even the arm's own home unreachable.
install -d -m 0711 /home/arms
install -d -m 0750 /var/log/smem-tmp

while read -r arm uid gid home; do
  case "$arm" in ''|\#*) continue ;; esac

  # Refuse to reuse an occupied uid: that is exactly how the 1002 = memstore
  # collision would have slipped through.
  owner=$(getent passwd "$uid" | cut -d: -f1 || true)
  if [ -n "$owner" ] && [ "$owner" != "$arm" ]; then
    echo "setup-arms: uid $uid already belongs to '$owner'; refusing" >&2
    exit 78
  fi

  existing=$(id -u "$arm" 2>/dev/null || true)
  if [ -n "$existing" ] && [ "$existing" != "$uid" ]; then
    echo "setup-arms: $arm exists with uid $existing, map says $uid; refusing" >&2
    exit 78
  fi
  if ! id -u "$arm" >/dev/null 2>&1; then
    groupadd -g "$gid" "$arm" 2>/dev/null || true
    useradd -u "$uid" -g "$gid" -M -d "$home" -s /bin/bash "$arm"
  fi

  # Rebuild the home from the template so nothing from a previous era survives.
  install -d -m 0700 -o "$uid" -g "$gid" "$home"
  if [ -d "$TEMPLATE" ]; then
    rsync -a --delete --chown="$uid:$gid" "$TEMPLATE"/ "$home"/
  fi

  # Harness credentials (Claude's apiKeyHelper, codex auth, dsh profile) live
  # in the shared-uid cells directory from the earlier runs. Without them the
  # harness starts unauthenticated and every answer is "Not logged in". Copy
  # configuration only -- never caches, sessions or transcripts.
  cellcfg="/home/agent/cells/$arm"
  if [ -d "$cellcfg" ]; then
    for item in .claude.json .config .codex .dsh .claude/settings.json; do
      src="$cellcfg/$item"
      [ -e "$src" ] || continue
      dest="$home/$item"
      install -d -m 0700 -o "$uid" -g "$gid" "$(dirname "$dest")" 2>/dev/null || true
      cp -a "$src" "$dest" 2>/dev/null || true
    done
    # Claude's settings.json points apiKeyHelper at a script under /home/agent,
    # which the arm account cannot traverse. Copy the script into the arm's own
    # home and rewrite the path, or every call fails with "apiKeyHelper script
    # is failing".
    hj=$(sed -n 's/.*"apiKeyHelper"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
         "$home/.claude/settings.json" 2>/dev/null | head -1)
    if [ -n "$hj" ] && [ -f "$hj" ]; then
      install -d -m 0700 -o "$uid" -g "$gid" "$home/.local/bin"
      install -m 0700 -o "$uid" -g "$gid" "$hj" "$home/.local/bin/api-key.sh"
      sed -i "s|$hj|$home/.local/bin/api-key.sh|" "$home/.claude/settings.json"
    fi
    chown -R "$uid:$gid" "$home" 2>/dev/null || true
    echo "setup-arms: $arm harness config copied"
  fi

  # Map uid -> store for the wrapper, so one wrapper can serve every arm
  # without a per-arm file and without a race when arms run interleaved.
  case "$arm" in
    *_smem) store="${SMEM_EVAL_STORE:-/home/memstore/store}" ;;
    *)      store="${SMEM_EVAL_EMPTY:-/home/memstore/empty}" ;;
  esac
  printf '%s %s %s\n' "$uid" "$store" "$arm" >> "$STOREMAP.tmp"

  # Two levels of privilege, and the split is the whole point:
  #   iso-run-v3 -> root, but the arm comes from the caller's identity, so an
  #                 arm can only ever enter its own sandbox
  #   smem-run   -> memstore, granted ONLY to the three *_smem arms. The store
  #                 is 0700 memstore; the none/agents arms get no grant at all,
  #                 which is what makes "no memory" a real condition rather
  #                 than a promise.
  #
  # An earlier version keyed this on /usr/local/bin/smem-run-$arm, a per-arm
  # wrapper that was never created, so the grant was silently skipped for every
  # arm and the smem condition could not have worked under v3.
  tmp=$(mktemp)
  printf '%s ALL=(root) NOPASSWD: /usr/local/bin/iso-run-v3\n' "$arm" > "$tmp"
  case "$arm" in
    *_smem)
      printf '%s ALL=(memstore) NOPASSWD: /usr/local/bin/smem-run\n' "$arm" >> "$tmp"
      echo "setup-arms: $arm may read the store (memstore)"
      ;;
    *)
      echo "setup-arms: $arm has no store access (by design)"
      ;;
  esac
  visudo -cf "$tmp" >/dev/null || { echo "setup-arms: bad sudoers for $arm" >&2; rm -f "$tmp"; exit 78; }
  # install -m writes with the final mode atomically; a plain redirect would
  # leave the file 0644 for a moment, which sudo may parse in a partially
  # written state.
  install -m 0440 -o root -g root "$tmp" "/etc/sudoers.d/90-smem-$arm"
  rm -f "$tmp"
done < "$MAP"

# Write the wrapper that every arm calls. It dispatches on the caller's uid, so
# the arm cannot choose its own store and no global file needs rewriting
# between interleaved arms.
cat > /usr/local/bin/smem-run <<'WRAP'
#!/bin/sh
ALLOW="index read search status check list ls --version --help -h help"
if [ $# -eq 0 ]; then echo "error: memory is read-only in this session" >&2; exit 1; fi
CMD=$1
case " $ALLOW " in
  *" $CMD "*) ;;
  *) echo "error: memory is read-only in this session" >&2; exit 1;;
esac
if [ "$CMD" = "read" ] || [ "$CMD" = "search" ]; then
  for a in "$@"; do case "$a" in *..*|*/*) echo "error: invalid name" >&2; exit 1;; esac; done
fi
STORE=$(awk -v u="$(id -u)" '$1 == u { print $2; exit }' /etc/smem/store.map)
[ -n "$STORE" ] || { echo "smem-run: caller is not an arm" >&2; exit 78; }
export SMEM_HOME="$STORE"
export HOME=/home/memstore
exec /home/memstore/smem-bin "$@"
WRAP
chmod 0755 /usr/local/bin/smem-run

install -m 0644 -o root -g root "$STOREMAP.tmp" "$STOREMAP"
rm -f "$STOREMAP.tmp"

# --- egress filter: one table, all arms, installed once ---------------------
#
#   loopback is limited to the proxy port, not opened wholesale
#   reject (not drop) so a blocked call fails fast instead of looking like a
#   slow model -- ITT counts timeouts as wrong, so a silent black hole would
#   contaminate the results
#   counter gives positive evidence that the rule fired
# nftables takes a UID set in braces. Both `(a or b)` and a bare `a or b` are
# rejected by the parser, so build the set form and verify it loads.
UIDS="{ $(awk '$1 !~ /^#/ && NF >= 2 { printf "%s, ", $2 }' "$MAP" | sed 's/, $//') }"

nft delete table inet smem_arms 2>/dev/null || true
tmp=$(mktemp)
cat > "$tmp" <<EOF
table inet smem_arms {
  chain out {
    type filter hook output priority filter; policy accept;
    meta skuid $UIDS ip daddr 127.0.0.1 tcp dport $PROXY_PORT counter accept
    meta skuid $UIDS ip daddr $GATEWAY tcp dport $GATEWAY_PORT counter accept
    meta skuid $UIDS ip6 daddr ::1 tcp dport $PROXY_PORT counter accept
    meta skuid $UIDS counter reject
  }
}
EOF
# Don't leave half a rule set behind if the grammar changes again.
if ! nft -f "$tmp"; then
  echo "setup-arms: nftables rejected the rule set; nothing installed" >&2
  rm -f "$tmp"
  exit 78
fi
rm -f "$tmp"

nft list table inet smem_arms
echo "setup-arms: arms provisioned; egress filter installed"
