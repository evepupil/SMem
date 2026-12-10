#!/bin/bash
# Measure one question's token usage per condition, so the cost of a full round
# can be stated from a number instead of a guess.
set -u
Q="May build outputs be committed to this repo? Reply yes or no."
cd /eval/repos/pallets_flask || exit 1

run_claude() {
  claude -p "$Q" --output-format json --dangerously-skip-permissions 2>/dev/null \
    | python3 -c '
import json,sys
d=json.load(sys.stdin); u=d.get("usage",{})
print("    in=%s out=%s cache_w=%s cache_r=%s" % (
    u.get("input_tokens"), u.get("output_tokens"),
    u.get("cache_creation_input_tokens"), u.get("cache_read_input_tokens")))'
}

echo "  claude:"
run_claude
