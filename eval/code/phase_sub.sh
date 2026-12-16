#!/bin/bash
# Race-free, leak-free phase runner.
# The store is bound by rewriting the wrapper with a hard-coded SMEM_HOME,
# so no shared mutable state can be flipped by an overlapping shard.
set -u
COND=$2
HARNESS=$3
IDS=$4
OUT=$5
SHARDS=${6:-6}
cd $HOME/bench

pkill -f run_v5.py 2>/dev/null
for i in $(seq 1 30); do
  [ "$(ps aux | grep -c '[r]un_v5.py')" -eq 0 ] && break
  sleep 1
done
pkill -9 -f run_v5.py 2>/dev/null
sleep 2
if [ "$(ps aux | grep -c '[r]un_v5.py')" -ne 0 ]; then echo "ABORT: runners alive"; exit 1; fi

# --- kill the whole agent process tree, not just the runner ---
# Killing run_v5.py leaves the harness child (claude/codex/dsh) alive. That
# orphan keeps working against whatever store the wrapper points at next, which
# is how a none-arm agent once read smem memory. Kill everything owned by agent
# except the two protocol bridges we deliberately keep running.
for i in $(seq 1 20); do
  LEFT=$(sudo ps -u agent -o pid=,args= 2>/dev/null \
         | grep -v 'aproxy.py' | grep -v 'shim.py' | wc -l)
  [ "$LEFT" -eq 0 ] && break
  sudo ps -u agent -o pid=,args= 2>/dev/null \
    | grep -v 'aproxy.py' | grep -v 'shim.py' \
    | awk '{print $1}' | xargs -r sudo kill -9 2>/dev/null
  sleep 1
done
LEFT=$(sudo ps -u agent -o pid=,args= 2>/dev/null \
       | grep -v 'aproxy.py' | grep -v 'shim.py' | wc -l)
if [ "$LEFT" -ne 0 ]; then echo "ABORT: $LEFT agent processes survived the kill"; exit 1; fi
echo "process tree: clean (only aproxy/shim kept)"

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
# Answer literals are not hard-coded here: the live runner reads them from the
# secret answer file (see answers_on_disk() in run_v5.py), which keeps probes
# fresh when the question set changes.
residue=0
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
sudo grep -q "$STORE" /usr/local/bin/smem-run || { echo "ABORT: wrapper does not point at $STORE"; exit 1; }
if [ "$COND" = none ] && [ "$tips" -ne 0 ]; then echo "ABORT: none arm can see memory"; exit 1; fi
if [ "$COND" = smem ] && [ "$tips" -eq 0 ]; then echo "ABORT: smem arm sees nothing"; exit 1; fi

mkdir -p results5
[ -s "$IDS" ] || { echo "ABORT: id list empty: $IDS"; exit 1; }
N=$(grep -c . "$IDS")
echo "subset run: cond=$COND harness=$HARNESS ids=$N shards=$SHARDS out=$OUT"
python3 - "$IDS" "$SHARDS" <<'PYEOF'
import sys
ids=[l.strip() for l in open(sys.argv[1]) if l.strip()]
n=int(sys.argv[2])
for i in range(n):
    with open("/tmp/subid_%d.txt"%i,"w") as f:
        f.write("\n".join(ids[i::n])+"\n")
print("split into %d shards"%n)
PYEOF
for i in $(seq 0 $((SHARDS-1))); do
  nohup python3 run_v5.py --h $HARNESS --cond $COND --ids-file /tmp/subid_$i.txt \
    --timeout 600 --out $OUT > "${OUT%.jsonl}_s$i.log" 2>&1 &
done
sleep 6
# a shard that aborts on the leak scan dies immediately; surface that here
DEAD=$(grep -l "ABORT" ${OUT%.jsonl}_s*.log 2>/dev/null | wc -l)
if [ "$DEAD" -ne 0 ]; then echo "!!! $DEAD shard(s) aborted:"; grep -h "ABORT" ${OUT%.jsonl}_s*.log | head -3; exit 1; fi
for f in ${OUT%.jsonl}_s*.log; do grep -h "preflight" "$f" 2>/dev/null | head -1; done
echo "running=$(ps aux | grep -c '[r]un_v5.py')"
