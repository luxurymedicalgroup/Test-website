#!/bin/sh
# Bundle the three.js "Silk" scene (design v5). Needs: npm i three esbuild (in _3d/node_modules or on NODE_PATH)
set -e
cd "$(dirname "$0")"
npx esbuild src/silk.js --bundle --format=esm --minify --target=es2019 --legal-comments=none --outfile=../assets/v5/silk.min.js
