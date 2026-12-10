#!/bin/sh
# Pull a finished interleaved run into the package and regenerate everything.
#
# Usage:
#   code/ingest_run.sh <remote> <remote_results_dir> [label]
#
# Example:
#   code/ingest_run.sh <eval-host> <remote-results-dir> interleaved
#
# Copies the six arms into data/<label>/, re-runs the analysis (which picks the
# directory up automatically), and regenerates report.html. Nothing is deleted:
# the previous run stays where it is so both can be compared.

set -e
REMOTE=${1:?usage: ingest_run.sh <remote> <remote_dir> [label]}
RDIR=${2:?usage: ingest_run.sh <remote> <remote_dir> [label]}
LABEL=${3:-interleaved}

cd "$(dirname "$0")/.."
mkdir -p "data/$LABEL"

for arm in claude_smem claude_none codex_smem codex_none dsh_smem dsh_none; do
  file="h_$arm.jsonl"
  scp -q "$REMOTE:$RDIR/$file" "data/$LABEL/$arm.jsonl"
  n=$(wc -l < "data/$LABEL/$arm.jsonl" | tr -d ' ')
  echo "  $arm: $n rows"
  if [ "$n" -ne 150 ]; then
    echo "ABORT: $arm has $n rows, expected 150" >&2
    exit 1
  fi
done

python3 code/analyze.py
python3 gen_report.py
shasum -a 256 data/*.jsonl data/run1/*.jsonl "data/$LABEL"/*.jsonl \
  data/questions.json data/answers.json repos.json \
  code/*.py code/*.sh code/guard/*.txt code/guard/*.sh code/guard/*.py \
  2>/dev/null > data/MANIFEST.sha256

echo
echo "verifying manifest:"
shasum -a 256 -c data/MANIFEST.sha256 | grep -vc OK || true
echo "done. stats.json and report.html regenerated."
