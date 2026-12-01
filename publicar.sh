#!/usr/bin/env bash
# Copia la web generada a public/ y la despliega en bernabeu.ulpio.app.
# La usan los workflows de GitHub Actions; en local también funciona (npx wrangler login).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf public && mkdir public
cp index.html public/
printf '/*\n  X-Robots-Tag: noindex, nofollow\n' > public/_headers
npx -y wrangler@4 deploy
