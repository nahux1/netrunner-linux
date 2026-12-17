#!/usr/bin/env bash
# NetRunner Linux — construye la ISO. Ejecutar:  sudo ./construir.sh
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID -eq 0 ]] || { echo "Ejecuta con sudo: sudo ./construir.sh"; exit 1; }
[[ -d perfil ]] || { echo "Primero ejecuta ./preparar-perfil.sh"; exit 1; }

rm -rf work
mkarchiso -v -w work -o salida perfil
rm -rf work
chown -R "${SUDO_USER:-root}:" salida
ls -lh salida
