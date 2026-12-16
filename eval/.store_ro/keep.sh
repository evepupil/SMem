set -euo pipefail
KEEP_COUNT=08
if [ "$KEEP_COUNT" -gt 0 ] 2>/dev/null; then
  echo "tail -n +$((KEEP_COUNT + 1))"
fi
echo done
