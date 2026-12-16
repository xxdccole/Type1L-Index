#!/bin/bash
# Rebuild + verify the compact Dec 10 canvas source end-to-end. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules ] || npm i typescript@5 @types/react esbuild react@18 react-dom@18 >/dev/null
python3 make_reference.py
node evaldata.js ../reference-1210-fixed-expanded.tsx /tmp/ref.json
python3 compact.py /tmp/ref.json
node verify.js
cp ../canvas-2026-12-10-compact.tsx tc/compact.tsx && node_modules/.bin/tsc -p tc/ts-compact.json && echo "tsc --noEmit (strict) OK" && rm tc/compact.tsx
node render.js ../canvas-2026-12-10-compact.tsx /tmp/h-cmp.html; node render.js ../reference-1210-fixed-expanded.tsx /tmp/h-ref.html
cmp /tmp/h-cmp.html /tmp/h-ref.html && echo "server-rendered HTML identical to the uncompacted reference"
# generator test: compact Dec 9 source + v2 ops == compact Dec 10
python3 make_reference.py ../live-1209.tsx ../test-1209/reference-1209-fixed-expanded.tsx
node evaldata.js ../test-1209/reference-1209-fixed-expanded.tsx /tmp/ref09.json
python3 compact.py /tmp/ref09.json ../test-1209/reference-1209-fixed-expanded.tsx ../test-1209/compact-1209.tsx
python3 ../../make_edit_ops_v2.py ../test-1209/compact-1209.tsx ../test-1209/v2-out
node render.js ../test-1209/v2-out/canvas-2026-12-10-proposed.tsx /tmp/h-v2.html
cmp /tmp/h-v2.html /tmp/h-cmp.html && echo "generator v2 on compact Dec 9 reproduces the compact Dec 10 render exactly"
