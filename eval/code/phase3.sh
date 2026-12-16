#!/bin/bash
# ARCHIVED: pre-hardening version, kept for the record. Answer literals in the
# leak-scan needles were replaced with placeholders; the live version reads
# them from the secret answer file instead of hard-coding them.
# Race-free, leak-free phase runner.
# The store is bound by rewriting the wrapper with a hard-coded SMEM_HOME,
# so no shared mutable state can be flipped by an overlapping shard.
set -u
COND=$1
cd "${SMEM_EVAL_BENCH:?set SMEM_EVAL_BENCH}"

pkill -f run_v5.py 2>/dev/null
for i in $(seq 1 30); do
  [ "$(ps aux | grep -c '[r]un_v5.py')" -eq 0 ] && break
  sleep 1
done
pkill -9 -f run_v5.py 2>/dev/null
sleep 2
if [ "$(ps aux | grep -c '[r]un_v5.py')" -ne 0 ]; then echo "ABORT: runners alive"; exit 1; fi

# --- purge every trace of previous runs (harness state) ---
sudo rm -rf /home/agent/cells/*/.claude \
            /home/agent/cells/*/.cache \
            /home/agent/cells/*/.codex \
            /home/agent/cells/*/.dsh/sessions \
            /home/agent/cells/*/.claude.json
sudo rm -rf /home/agent/cells/*/.npm
# agents spill notes into /tmp; that is a cross-phase leak channel
# agents spill whole sessions and tool output into /tmp; wipe recursively.
# Only our own proxy scripts and the wrapper template may survive.
sudo find /tmp -mindepth 1 -maxdepth 1 \
  ! -name 'aproxy.py' ! -name 'shim.py' ! -name 'wrap.sh' \
  -exec rm -rf {} + 2>/dev/null
residue=$(sudo -u agent grep -rl '<redacted-approver>\|<redacted-approver>\|<redacted-mirror>\|<redacted-approver>' /tmp 2>/dev/null | wc -l)
if [ "$residue" -ne 0 ]; then echo "ABORT: $residue answer files in /tmp"; exit 1; fi
# only conversation-bearing files matter
left=$(sudo find /home/agent/cells -type f \( -name '*.jsonl' -o -name '*.zstd' -o -name '*.sqlite' \) 2>/dev/null | wc -l)
if [ "$left" -ne 0 ]; then
  echo "ABORT: $left conversation files remain"
  sudo find /home/agent/cells -type f \( -name '*.jsonl' -o -name '*.zstd' -o -name '*.sqlite' \) 2>/dev/null | head -5
  exit 1
fi
echo "purge verified: 0 conversation files"

# --- restore static per-cell config ---
for h in claude codex dsh; do
  for c in smem none; do
    d=/home/agent/cells/${h}_${c}
    sudo mkdir -p $d
    case $h in
      claude) sudo mkdir -p $d/.claude $d/.config/claude-code
              sudo cp $HOME/bench/cfg/claude_${c}.json $d/.claude/settings.json
              sudo cp -a $HOME/bench/cfg/claude-code-config/. $d/.config/claude-code/ 2>/dev/null;;
      codex)  sudo mkdir -p $d/.codex
              sudo cp $HOME/bench/cfg/codex_${c}.toml $d/.codex/config.toml;;
      dsh)    sudo mkdir -p $d/.dsh
              sudo cp $HOME/.dsh/.credentials.yaml $d/.dsh/
              sudo rm -rf $d/.dsh/profiles
              sudo cp -a $HOME/.dsh/profiles $d/.dsh/profiles;;
    esac
    sudo chown -R agent:agent $d
  done
done

# --- bind the store (single fixed wrapper, read-only memory interface) ---
# Agents may query memory but must not mutate it: a write during the run would
# leak answers into later questions and break the isolation between items.
if [ "$COND" = smem ]; then STORE=/home/memstore/store; else STORE=/home/memstore/empty; fi
[ -s $HOME/bench/wrap.sh ] || { echo "ABORT: wrapper template missing"; exit 1; }
sudo sed "s|__STORE__|$STORE|" $HOME/bench/wrap.sh | sudo tee /usr/local/bin/smem-run >/dev/null
sudo chown root:memstore /usr/local/bin/smem-run
sudo chmod 750 /usr/local/bin/smem-run
echo "$COND" | sudo tee /home/memstore/mode >/dev/null

# rebuild the none store so nothing from any earlier run can survive
if [ "$COND" = none ]; then
  sudo rm -rf /home/memstore/empty
  sudo mkdir -p /home/memstore/empty/global
  sudo sh -c 'printf "# Global Memory Index\n" > /home/memstore/empty/global/MEMORY.md'
  sudo chown -R memstore:memstore /home/memstore/empty
  echo "rebuilt empty store"
fi

# hard guard: the empty store must stay empty, the populated one must not
if [ "$COND" = none ]; then
  bad=$(sudo find /home/memstore/empty -name '*.md' ! -path '*/global/MEMORY.md' | wc -l)
  if [ "$bad" -ne 0 ]; then echo "ABORT: empty store has $bad note files"; exit 1; fi
fi
tips=0
for r in django_django tiangolo_typer pallets_flask vuejs_core redis_redis; do
  n=$(sudo -u agent bash -c "cd /home/agent/bench/thin/$r && /home/agent/bench/smem index --json" 2>/dev/null \
      | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['project'].get('topic_count') or 0)" 2>/dev/null || echo 0)
  tips=$((tips + n))
done
echo "verify: sampled project topics across 5 repos = $tips"
if [ "$COND" = none ] && [ "$tips" -ne 0 ]; then echo "ABORT: none arm can see memory"; exit 1; fi
if [ "$COND" = smem ] && [ "$tips" -eq 0 ]; then echo "ABORT: smem arm sees nothing"; exit 1; fi

mkdir -p results5
true  # keep existing rows so a rerun resumes
for h in claude codex dsh; do
  # a single question may not hold a shard hostage: cap every turn at 300 s
  TO=600
  for off in 0 25 50 75 100 125; do
    nohup python3 run_v5.py --h $h --cond $COND --idx $off --n 25 --timeout $TO \
      --out results5/${h}_${COND}.jsonl > results5/${h}_${COND}_$off.log 2>&1 &
  done
done
sleep 4
echo "phase=$COND store=$STORE running=$(ps aux | grep -c '[r]un_v5.py')"
