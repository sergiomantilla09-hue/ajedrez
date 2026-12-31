#!/bin/sh
# Arma dist/: lo que se publica en Cloudflare. Lo que pasa de 25 MiB (tope por archivo) se parte, y nube/worker.js lo entrega entero.
# Falla si algo pasa de los límites del plan gratis (20.000 archivos) o si la versión no coincide.
set -e
cd "$(dirname "$0")/.."
sueltos=$(git ls-files -o --exclude-standard -x dist -x .wrangler -x node_modules)
[ -z "$sueltos" ] || { echo "Hay archivos sin agregar a git, que no se publicarían: $sueltos" >&2; exit 1; }
# cada videoclase anunciada tiene su audio: en git (las primeras) o en Cloudflare (materiales.txt, lo escribe nube/subir.sh)
grep -o '"id":"[^"]*"\|"h":"[^"]*"' animadas/indice.json | cut -d'"' -f4 | paste -d- - - | while read -r l; do
  { git ls-files; cut -d' ' -f3 materiales.txt; } | grep -qx "voz/lecciones/$l.m4a" || { echo "Falta el audio de $l: sh nube/subir.sh voz/lecciones/$l.m4a" >&2; exit 1; }
done
rm -rf dist; mkdir dist
# solo archivos de git, sin las herramientas con las que se construye la app
git ls-files -z | grep -zvE '^(nube|nube-avances|pruebas|niveles|estudio|foto|plan|\.github)/|\.(py|sh|md|jsonc|jsonl)$|^\.gitignore$|^materiales\.txt$' \
  | xargs -0 cp --parents -t dist
find dist -type f -size +26214400c | while read -r f; do
  split -b 20971520 -d -a 2 "$f" "$f.parte-"
  echo "{\"total\":$(wc -c < "$f"),\"partes\":$(ls "$f".parte-* | wc -l)}" > "$f.partes.json"
  rm "$f"; echo "partido: $f"
done
n=$(find dist -type f | wc -l)
[ "$n" -le 20000 ] || { echo "$n archivos: el plan gratis admite 20.000" >&2; exit 1; }
[ "$(cat dist/version.txt)" = "$(sed -n 's/.*const APPV="\([0-9]*\)".*/\1/p' dist/index.html)" ] || { echo "La versión no coincide: usa ./publicar.sh" >&2; exit 1; }
echo "dist/ listo: versión $(cat dist/version.txt), $n archivos, $(du -sh dist | cut -f1)"
