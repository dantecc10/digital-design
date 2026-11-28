#!/usr/bin/env bash
# ============================================================================
# simular.sh - Regresion de todos los testbenches del repositorio
# ============================================================================
#
# Uso:
#   tools/ci/simular.sh                       todos los testbenches
#   tools/ci/simular.sh --tb mux_tb           solo los que contengan "mux_tb"
#   tools/ci/simular.sh -p p06_multiplexor    solo una practica
#   tools/ci/simular.sh --json informe.json   ademas, informe legible por maquina
#
# Cada testbench se ejecuta con FORCE_SIM=1 para que la pasada sea real, no
# el sello de una ejecucion anterior. Se captura toda la salida y se decide
# el resultado por el codigo de salida de `make sim` (un assert con severity
# failure hace que GHDL devuelva error).
# ============================================================================

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FILTRO_TB="${TB:-}"
FILTRO_P="${P:-}"
SALIDA_JSON=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --tb)        FILTRO_TB="$2"; shift 2 ;;
        -p|--practica) FILTRO_P="$2"; shift 2 ;;
        --json)      SALIDA_JSON="$2"; shift 2 ;;
        -h|--help)   sed -n '2,16p' "$0"; exit 0 ;;
        *) echo "simular.sh: opcion desconocida: $1" >&2; exit 2 ;;
    esac
done

TMP_TSV="$(mktemp)"
trap 'rm -f "$TMP_TSV"' EXIT

total=0
pasados=0
fallidos=0

printf '%-26s %-30s %s\n' "PRACTICA" "TESTBENCH" "RESULTADO"
printf '%s\n' "------------------------------------------------------------------------------"

for directorio in "$REPO_ROOT"/practicas/*/; do
    [[ -d "$directorio" ]] || continue
    practica="$(basename "$directorio")"
    if [[ -n "$FILTRO_P" && "$practica" != *"$FILTRO_P"* ]]; then
        continue
    fi

    for tb_path in "$directorio"/*_tb.vhd; do
        [[ -e "$tb_path" ]] || continue
        tb="$(basename "$tb_path")"
        if [[ -n "$FILTRO_TB" && "$tb" != *"$FILTRO_TB"* ]]; then
            continue
        fi

        total=$((total + 1))
        salida="$(make --no-print-directory -C "$directorio" sim \
                    TB="$tb" FORCE_SIM=1 2>&1)"
        estado=$?

        if [[ $estado -eq 0 ]]; then
            printf '%-26s %-30s %s\n' "$practica" "$tb" "OK"
            pasados=$((pasados + 1))
            resultado="paso"
        else
            printf '%-26s %-30s %s\n' "$practica" "$tb" "FALLO"
            echo "$salida" | sed 's/^/    /' | tail -25
            fallidos=$((fallidos + 1))
            resultado="fallo"
        fi

        # El TSV se convierte a JSON al final. Saltos de linea y tabuladores
        # de la salida se cambian por espacios para no romper las filas.
        campo_salida="${salida//$'\n'/ }"
        campo_salida="${campo_salida//$'\t'/ }"
        printf '%s\t%s\t%s\t%s\n' "$practica" "$tb" "$resultado" "$campo_salida" >>"$TMP_TSV"
    done
done

printf '%s\n' "------------------------------------------------------------------------------"
printf 'Total: %d   Pasan: %d   Fallan: %d\n' "$total" "$pasados" "$fallidos"

if [[ -n "$SALIDA_JSON" ]]; then
    python3 - "$TMP_TSV" "$SALIDA_JSON" "$total" "$pasados" "$fallidos" <<'PY'
import json, sys
from datetime import datetime, timezone

ts_path, out_path, total, pasados, fallidos = sys.argv[1:6]
resultados = []
with open(ts_path, encoding="utf-8") as f:
    for linea in f:
        practica, tb, estado, salida = linea.rstrip("\n").split("\t", 3)
        resultados.append({
            "practica": practica,
            "testbench": tb,
            "estado": estado,
            "salida": salida,
        })
informe = {
    "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "total": int(total),
    "pasados": int(pasados),
    "fallidos": int(fallidos),
    "resultados": resultados,
}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(informe, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"Informe JSON: {out_path}")
PY
fi

if [[ $fallidos -gt 0 ]]; then
    exit 1
fi
if [[ $total -eq 0 ]]; then
    echo "simular.sh: no se encontro ningun testbench" >&2
    exit 2
fi
exit 0
