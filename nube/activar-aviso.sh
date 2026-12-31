#!/bin/sh
# Enciende el aviso de la mudanza: sh nube/activar-aviso.sh https://la-direccion-nueva/
# Para apagarlo: sh nube/activar-aviso.sh ""
set -e
cd "$(dirname "$0")/.."
case "$1" in ""|https://*/) ;; *) echo "La dirección empieza por https:// y termina en /" >&2; exit 1;; esac
sed -i "s|^  const NUEVA = \".*\";|  const NUEVA = \"$1\";|" nube/aviso-mudanza.js
cp nube/aviso-mudanza.js aviso-mudanza.js
grep -q 'src="aviso-mudanza.js' index.html || sed -i 's|^</body>|<script src="aviso-mudanza.js"></script>\n</body>|' index.html
grep -q '^window.__copia=' index.html || sed -i 's|^let lvTmp=0;$|window.__copia={guardar:bkSave,traer:bkLoad};\n&|' index.html
grep -q '^window.__copia=' index.html && grep -q 'src="aviso-mudanza.js' index.html || { echo "No encontré dónde engancharlo en index.html" >&2; exit 1; }
./publicar.sh
