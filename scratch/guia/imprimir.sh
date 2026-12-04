#!/bin/bash
# Gera o guia do scratch em PDF (Git Bash no Windows, com o Chrome instalado).
set -e
cd "$(dirname "$0")"
python gerar_guia.py
chrome="/c/Program Files/Google/Chrome/Application/chrome.exe"
"$chrome" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$(cygpath -w "$PWD/guia-scratch.pdf")" "file:///$(cygpath -m "$PWD/guia-scratch.html")"
echo "gerado: scratch/guia/guia-scratch.pdf"
