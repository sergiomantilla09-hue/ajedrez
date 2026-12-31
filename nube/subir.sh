#!/bin/sh
# Guarda archivos pesados en Cloudflare (R2, «ajedrez-materiales») en vez de en GitHub, y comprueba que quedaron idénticos.
# Uso: sh nube/subir.sh voz/lecciones/tema-abc123.m4a [...]   La ruta es la misma que pide la app.
# La llave la pone el entorno al salir (secreto de red de api.cloudflare.com): no se escribe ni se lee aquí.
set -e
cd "$(dirname "$0")/.."
grep -q '^ *"r2_buckets"' wrangler.jsonc || { echo "El almacén aún no está encendido: por ahora el archivo va a GitHub como antes" >&2; exit 1; }
API="${MATERIALES_API:-https://api.cloudflare.com/client/v4}/accounts/d295f7e72bf71c211b643c504c300c8b/r2/buckets/ajedrez-materiales/objects"
touch materiales.txt; t=$(mktemp); trap 'rm -f "$t"' EXIT
for f in "$@"; do
  [ -f "$f" ] || { echo "No existe: $f" >&2; exit 1; }
  case "$f" in /*|./*|*..*|*[!A-Za-z0-9._/-]*) echo "Ruta no válida (desde la raíz, sin espacios ni tildes): $f" >&2; exit 1;; esac
  case "$f" in *.m4a|*.mp3|*.mp4|*.webp|*.png|*.jpg|*.svg|*.json|*.pdf) ;; *) echo "nube/worker.js no conoce este tipo: $f" >&2; exit 1;; esac
  n=$(wc -c < "$f"); [ "$n" -le 26214400 ] || { echo "Pasa de 25 MiB: $f" >&2; exit 1; }
  suma=$(sha256sum "$f" | cut -d' ' -f1); viejo=$(awk -v f="$f" '$3==f{print $1}' materiales.txt)
  [ "$viejo" != "$suma" ] || { echo "ya estaba: $f"; continue; }
  [ -z "$viejo" ] || { echo "Ya hay otro contenido con ese nombre; el nombre debe cambiar: $f" >&2; exit 1; }
  # lo gratis son 10 GB: se frena antes de que cobren
  total=$(awk -v n="$n" '{s+=$2} END{print s+n}' materiales.txt)
  [ "$total" -le 9500000000 ] || { echo "El almacén gratis (10 GB) está casi lleno: seguir cuesta dinero y lo decide Sergio" >&2; exit 1; }
  clave=$(printf %s "$f" | sed 's|/|%2F|g')
  curl -fsS --retry 3 -X PUT -H "Content-Type: application/octet-stream" --data-binary "@$f" "$API/$clave" > /dev/null
  curl -fsS --retry 3 -o "$t" "$API/$clave"; cmp "$f" "$t"
  echo "$suma $n $f" >> materiales.txt
  # el archivo sigue en esta carpeta para probar, pero git ya no lo mira
  git rm -q --cached --ignore-unmatch "$f"; e=$(git rev-parse --git-path info/exclude); mkdir -p "$(dirname "$e")"; echo "/$f" >> "$e"
  echo "guardado: $f"
done
# Sergio pidió que se le avise con urgencia (31-dic-2026): todo lo que entra al almacén pasa por aquí
usado=$(awk '{s+=$2} END{printf "%.0f", s}' materiales.txt)
[ "$usado" -lt 7000000000 ] || echo "URGENTE: el almacén va en $((usado / 1000000)) MB de 10.000 gratis. Avísale YA a Sergio en el chat, antes de seguir." >&2
