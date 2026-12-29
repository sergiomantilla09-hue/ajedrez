#!/bin/sh
# Arma dist/: lo que se publica en Cloudflare. El audio de nube/audio.txt queda fuera porque va a R2.
# Falla si algo pasa de los límites de Cloudflare (25 MiB por archivo; 20.000 archivos en el plan gratis).
set -e
cd "$(dirname "$0")/.."
sueltos=$(git ls-files -o --exclude-standard -x dist -x .wrangler -x node_modules)
[ -z "$sueltos" ] || { echo "Hay archivos sin agregar a git, que no se publicarían: $sueltos" >&2; exit 1; }
rm -rf dist; mkdir dist
# solo archivos de git, sin las herramientas con las que se construye la app
git ls-files -z | grep -zvE '^(nube|pruebas|niveles|estudio|foto|plan|\.github)/|\.(py|sh|md|jsonc|jsonl)$|^\.gitignore$' \
  | grep -zvE "^($(paste -sd'|' nube/audio.txt))/" | xargs -0 cp --parents -t dist
grande=$(find dist -type f -size +26214400c)
[ -z "$grande" ] || { echo "Pasan de 25 MiB (van a R2, ver nube/audio.txt): $grande" >&2; exit 1; }
n=$(find dist -type f | wc -l)
[ "$n" -le 20000 ] || { echo "$n archivos: el plan gratis admite 20.000" >&2; exit 1; }
[ "$(cat dist/version.txt)" = "$(sed -n 's/.*const APPV="\([0-9]*\)".*/\1/p' dist/index.html)" ] || { echo "La versión no coincide: usa ./publicar.sh" >&2; exit 1; }
echo "dist/ listo: versión $(cat dist/version.txt), $n archivos, $(du -sh dist | cut -f1)"
