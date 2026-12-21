#!/bin/sh
# Bundle the three.js scene. Needs: npm i three esbuild (anywhere on NODE_PATH or in _3d/node_modules)
set -e
cd "$(dirname "$0")"
npx esbuild src/scene.js --bundle --format=esm --minify --target=es2019 --legal-comments=none --outfile=../assets/3d/scene.min.js
