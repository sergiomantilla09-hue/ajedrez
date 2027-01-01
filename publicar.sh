#!/bin/sh
# Sube la versión en los tres lugares a la vez (sw.js, index.html, version.txt), así el teléfono se entera del cambio.
set -e
n=$(($(cat version.txt)+1))
sed -i "s/const CACHE = \"ajedrez-v[0-9]*\";/const CACHE = \"ajedrez-v$n\";/" sw.js
sed -i "s/const APPV=\"[0-9]*\";/const APPV=\"$n\";/" index.html
sed -i "s/\(src=\"[a-z-]*\.js?v=\)[0-9]*/\1$n/" index.html
echo $n > version.txt
echo "versión $n"
