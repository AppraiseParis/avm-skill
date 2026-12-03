#!/usr/bin/env bash
# Produit dist/avm.zip, à importer dans Claude ou ChatGPT. Les fichiers propres au cabinet
# (mon-bareme, mon-modele, ma-marque) sont inclus s'ils existent : c'est votre copie.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/avm.zip
zip -rq dist/avm.zip avm -x '*/__pycache__/*' '*.pyc' 'avm/sortie/*'
echo "dist/avm.zip"
