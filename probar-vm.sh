#!/usr/bin/env bash
# Arranca la ISO más reciente en una VM QEMU con UEFI (no necesita sudo).
set -euo pipefail
cd "$(dirname "$0")"
ISO=$(ls -t salida/*.iso | head -1)
exec run_archiso -u -i "$ISO"
