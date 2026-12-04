#!/bin/bash
# Compila o firmware pelo Docker (Git Bash), sem toolchain AVR no PC.
#   uso: firmware/compilar.sh <scratch|v3_mx> [keymap=mvac]
# Copia firmware/qmk/mvac_traveler para o clone do QMK (a fonte e esta pasta, nao o clone) e deixa o
# resultado em firmware/hex/mvac_traveler_<modelo>_<keymap>.hex.
# O clone fica em $QMK_DIR: git clone --depth 1 https://github.com/qmk/qmk_firmware, mais o submodulo lib/lufa.
set -e
modelo="$1"; keymap="${2:-mvac}"
case "$modelo" in scratch|v3_mx) ;; *) echo "uso: $0 <scratch|v3_mx> [keymap]"; exit 1 ;; esac
aqui="$(cd "$(dirname "$0")" && pwd)"
QMK_DIR="${QMK_DIR:-$HOME/hangar/Personal/Repos/qmk_firmware}"
destino="$QMK_DIR/keyboards/handwired/mvac_traveler"
[ -f "$QMK_DIR/Makefile" ] || { echo "clone do QMK nao encontrado em $QMK_DIR"; exit 1; }
rm -rf "${destino:?}" && cp -r "$aqui/qmk/mvac_traveler" "$destino"
MSYS_NO_PATHCONV=1 docker run --rm -v "$(cygpath -m "$QMK_DIR"):/qmk_firmware" -w /qmk_firmware ghcr.io/qmk/qmk_cli:latest \
    sh -c "git config --global --add safe.directory '*' && make handwired/mvac_traveler/$modelo:$keymap SKIP_GIT=yes"
mkdir -p "$aqui/hex"
cp "$QMK_DIR/handwired_mvac_traveler_${modelo}_${keymap}.hex" "$aqui/hex/mvac_traveler_${modelo}_${keymap}.hex"
echo "gerado: firmware/hex/mvac_traveler_${modelo}_${keymap}.hex"
