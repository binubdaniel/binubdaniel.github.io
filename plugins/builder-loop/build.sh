#!/usr/bin/env bash
# Rebuild the hosted Builder Loop plugin zip from this source tree.
# Output: public/builder-loop/builder-loop-plugin.zip (what the /builder-loop page serves).
# Run from anywhere: ./plugins/builder-loop/build.sh
set -euo pipefail
cd "$(dirname "$0")"

OUT="$(cd ../.. && pwd)/public/builder-loop/builder-loop-plugin.zip"
mkdir -p "$(dirname "$OUT")"
rm -f "$OUT"

# Drop build artifacts so they never ship in the zip.
find . -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
find . -name '.DS_Store' -delete 2>/dev/null || true

# Zip the plugin contents at archive root (.claude-plugin/, skills/, README.md),
# excluding this build script and any stray artifacts.
zip -rq "$OUT" . \
  -x 'build.sh' \
  -x '*/__pycache__/*' \
  -x '*.DS_Store'

echo "built $OUT ($(stat -f%z "$OUT" 2>/dev/null || stat -c%s "$OUT") bytes)"
unzip -l "$OUT" | awk 'NR>3 && $4 {print "  "$4}' | grep -v '/$' || true
