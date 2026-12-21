#!/bin/sh
# Bundle the three.js particle field (design v4). Needs: npm i three esbuild (in _3d/node_modules or on NODE_PATH)
set -e
cd "$(dirname "$0")"
npx esbuild src/aurum.js --bundle --format=esm --minify --target=es2019 --legal-comments=none --outfile=../assets/v4/aurum.min.js
