#!/usr/bin/env bash
#
# bootstrap-openxc7.sh - Prepara el toolchain libre para la Nexys 4 DDR
#
# Instala Nix (gestor de paquetes) y de su ahi el toolchain openXC7, que
# reemplaza a Vivado: GHDL + Yosys (sintesis VHDL), nextpnr-xilinx (place &
# route), Project X-Ray (bitstream) y openFPGALoader (programacion JTAG).
#
# Este script es la UNICA parte del montaje que necesita sudo. El resto
# (descargar y compilar el toolchain) lo hace `nix develop` sin privilegios.
#
# Uso:
#   bash tools/setup/bootstrap-openxc7.sh
#
# Es idempotente: se puede volver a ejecutar sin romper nada.
#
# Requiere: estar en Linux x86_64, con sudo y con ~10 GB libres en la particion
# donde se monte /nix.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

# --- Configuracion por entorno -----------------------------------------------
WITH_GTK="${WITH_GTK:-1}"    # GTKWave para ver waveforms de los testbenches
WITH_UDEV="${WITH_UDEV:-1}"  # reglas udev para programar la placa sin sudo
NIX_INSTALLER="${NIX_INSTALLER:-https://nixos.org/nix/install}"

# --- Presentacion ------------------------------------------------------------
if [[ -t 1 ]]; then
    B=$'\033[1m'; G=$'\033[32m'; Y=$'\033[33m'; R=$'\033[31m'; N=$'\033[0m'
else
    B=""; G=""; Y=""; R=""; N=""
fi

step() { printf '\n%s==> %s%s\n' "$B" "$1" "$N"; }
ok()   { printf '    %sOK%s   %s\n' "$G" "$N" "$1"; }
warn() { printf '    %sAVISO%s %s\n' "$Y" "$N" "$1"; }
die()  { printf '\n%sERROR%s %s\n' "$R" "$N" "$1" >&2; exit 1; }

have() { command -v "$1" >/dev/null 2>&1; }

# --- Comprobaciones previas -------------------------------------------------
step "Comprobando el sistema"
[[ "$(uname -m)" == "x86_64" ]] || die "Solo x86_64 (esta maquina es $(uname -m))"
have sudo || die "Se necesita sudo"
[[ "$(id -u)" != "0" ]] || die "Ejecutalo como usuario normal, no como root"
ok "$(. /etc/os-release && echo "$PRETTY_NAME") / kernel $(uname -r)"

LIBRE_GB="$(df -BG --output=avail / | tail -1 | tr -dc '0-9')"
printf '    %-13s %s GB libres en /\n' "disco:" "$LIBRE_GB"
if (( LIBRE_GB < 20 )); then
    warn "Poca espacio. El toolchain ocupa ~10 GB. Se intentara limpiar la cache de APT."
fi

# --- 1. Liberar espacio ------------------------------------------------------
step "1/5 Liberando espacio (cache de APT)"
CACHE_ANTES="$(du -sm /var/cache/apt 2>/dev/null | cut -f1 || echo 0)"
sudo apt-get clean
rm -rf "${XDG_CACHE_HOME:-$HOME/.cache}"/nix 2>/dev/null || true
CACHE_DESPUES="$(du -sm /var/cache/apt 2>/dev/null | cut -f1 || echo 0)"
ok "cache de APT: ${CACHE_ANTES} MB -> ${CACHE_DESPUES} MB"

# --- 2. Nix ------------------------------------------------------------------
step "2/5 Instalando Nix (sin daemon, en modo usuario)"
if have nix; then
    ok "Nix ya estaba instalado: $(nix --version 2>/dev/null | head -1)"
else
    # El instalador necesita sudo una unica vez para crear /nix.
    curl -fsSL "$NIX_INSTALLER" | bash -s -- --no-daemon --yes
    # El instalador modifica el PATH del shell, pero esta sesion ya esta corriendo.
    if [[ -s "$HOME/.nix-profile/etc/profile.d/nix.sh" ]]; then
        # shellcheck disable=SC1091
        . "$HOME/.nix-profile/etc/profile.d/nix.sh"
    fi
    have nix || die "Nix no quedo disponible; revisa el log anterior"
    ok "Nix instalado: $(nix --version 2>/dev/null | head -1)"
fi

# --- 3. Flakes ---------------------------------------------------------------
step "3/5 Activando flakes (necesario para el toolchain openXC7)"
CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/nix"
mkdir -p "$CONF_DIR"
CONF="$CONF_DIR/nix.conf"
touch "$CONF"
if grep -qE '^experimental-features' "$CONF"; then
    ok "ya estaba activado en $CONF"
else
    printf 'experimental-features = nix-command flakes\n' >>"$CONF"
    ok "escrito 'experimental-features = nix-command flakes' en $CONF"
fi
# En algunos kerneles el sandbox de Nix falla al crear namespaces de usuario.
# Si la compilacion falla con 'operation not permitted', descomentar esto:
#   printf 'sandbox = false\n' >> "$CONF"

# --- 4. GTKWave (opcional) ---------------------------------------------------
step "4/5 GTKWave para ver las simulaciones"
if (( WITH_GTK )); then
    if have gtkwave; then
        ok "ya estaba instalado"
    else
        if nix profile install nixpkgs#gtkwave >/dev/null 2>&1; then
            ok "GTKWave instalado (nix profile)"
        else
            warn "No se pudo instalar GTKWave. Alternativa: sudo apt install gtkwave"
        fi
    fi
else
    warn "omitido (WITH_GTK=0)"
fi

# --- 5. Reglas udev para programar la placa ----------------------------------
step "5/5 Permisos para programar la Nexys 4 DDR (FT2232HQ)"
if (( WITH_UDEV )); then
    RULES=/etc/udev/rules.d/70-openfpgaloader.rules
    if [[ -f "$RULES" ]]; then
        ok "reglas ya instaladas"
    else
        TMP="$(mktemp -d)"
        if curl -fsSL -o "$TMP/rules" \
            https://raw.githubusercontent.com/trabucayre/openFPGALoader/master/70-openfpgaloader.rules; then
            sudo install -m 0644 "$TMP/rules" "$RULES"
            sudo udevadm control --reload-rules
            sudo udevadm trigger
            ok "reglas instaladas en $RULES (tag uaccess, no hace falta grupo)"
        else
            warn "No se pudieron descargar las reglas. Descargalas a mano desde"
            warn "  https://github.com/trabucayre/openFPGALoader/tree/master/udev"
        fi
        rm -rf "$TMP"
    fi
else
    warn "omitido (WITH_UDEV=0)"
fi

# --- Resumen ----------------------------------------------------------------
step "Listo: siguiente paso"
cat <<EOF
    El toolchain se descarga y compila al entrar en el shell (tarda, es normal):

        cd $REPO_ROOT
        nix develop ${NIX_FLAKE:-github:openXC7/toolchain-nix} --command bash

    O para trabajar siempre dentro del entorno, anade a tu ~/.bashrc:

        export NIX_FLAKE=github:openXC7/toolchain-nix
        cd $REPO_ROOT && nix develop "\$NIX_FLAKE"

    Comprueba la placa cuando la conectes:
        openFPGALoader --detect
EOF
