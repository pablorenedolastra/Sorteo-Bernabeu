#!/usr/bin/env bash
# Copia la web generada a public/ y la despliega en bernabeu.ulpio.app.
# La usan los workflows de GitHub Actions; en local también funciona (npx wrangler login).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf public && mkdir public
# La app y lo que necesita para instalarse en el móvil (manifiesto, iconos y service worker).
cp index.html manifest.webmanifest sw.js icon.svg icon-180.png icon-192.png icon-512.png public/
printf '/*\n  X-Robots-Tag: noindex, nofollow\n' > public/_headers
npx -y wrangler@4 deploy
