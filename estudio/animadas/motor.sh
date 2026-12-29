#!/bin/sh
# Junta motor.js con three.js en animadas/motor.js. Uso: sh estudio/animadas/motor.sh
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); T=${TRABAJO:-/tmp/animadas}/motor; mkdir -p "$T"; cd "$T"
[ -d node_modules/three ] || npm install --no-audit --no-fund --silent three@0.188 esbuild
cp "$R/estudio/animadas/motor.js" fuente.js; npx esbuild fuente.js --bundle --minify --format=esm --legal-comments=eof --outfile="$R/animadas/motor.js" --log-level=error
