#!/usr/bin/env bash
#
# run.sh - Ejecuta una herramienta del toolchain, entrando en el entorno si hace falta.
#
# Se usa desde los Makefiles para no obligar a que el usuario entre y salga del
# shell de Nix a mano:
#
#     $(RUN) yosys -V
#     $(RUN) ghdl --version
#
# Si la herramienta ya esta en el PATH (porque el usuario esta dentro de
# `nix develop`) se ejecuta directamente, sin coste. Si no, se reenvuelve en
# `nix develop` una sola vez para ese comando.
#
# Variables de entorno reconocidas:
#   NIX_FLAKE   flake del toolchain (por defecto el de tools/nix/toolchain-nix)

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FLAKE="${NIX_FLAKE:-path:$REPO_ROOT/tools/nix/toolchain-nix}"

# El instalador de Nix no pudo tocar el PATH de esta sesion.
if ! command -v nix >/dev/null 2>&1; then
    for profile in nix-profile nix; do
        if [[ -s "$HOME/.$profile/etc/profile.d/nix.sh" ]]; then
            # shellcheck disable=SC1091
            . "$HOME/.$profile/etc/profile.d/nix.sh"
            break
        fi
    done
fi

if [[ $# -eq 0 ]]; then
    # Sin argumentos: abrir un shell interactivo con el toolchain dentro.
    exec nix develop "$FLAKE" --command bash
fi

# Solo se puede evitar el `nix develop` si YA estamos dentro de ese shell, o si
# lo que se pide es una herramienta del toolchain y esta en el PATH.
#
# Ojo con lo que NO se hace: un `command -v "$1"` a secas no sirve, porque
# sh, bash, python3, awk... ya estan en el PATH base del sistema. Con eso
# `run.sh sh -c '...'` se ejecutaria FUERA del entorno, sin PRJXRAY_DB_DIR y
# con el python3 equivocado, que es justo lo que necesita el generador del
# chipdb.
TOOLCHAIN='yosys ghdl nextpnr-xilinx nextpnr-himbaechel fasm2frames
           xc7frames2bit openFPGALoader gtkwave bbasm xilinx_gen.py xclogic'

if [[ -n "${IN_NIX_SHELL:-}" ]]; then
    exec "$@"
fi

for tool in $TOOLCHAIN; do
    if [[ "$1" == "$tool" ]] && command -v "$1" >/dev/null 2>&1; then
        exec "$@"
    fi
done

exec nix develop "$FLAKE" --command "$@"
