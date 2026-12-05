#!/bin/sh
# Construit vr/jeu-vr.js à partir de vr/src/main.js (three.js inclus, minifié)
# Prérequis : npm install three esbuild (dans un dossier de travail)
cd "$(dirname "$0")"
NODE_PATH="${NODE_PATH:-/tmp/threepkg/node_modules}" "${ESBUILD:-/tmp/threepkg/node_modules/.bin/esbuild}" src/main.js --bundle --minify --format=iife --target=es2020 --outfile=jeu-vr.js --log-level=warning
