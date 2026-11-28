#!/usr/bin/env python3
# ============================================================================
# vcd2json.py - Convierte un VCD de GHDL a JSON para el visor web
# ============================================================================
#
# Uso:
#   python3 tools/vcd2json.py build/onda-mux_tb.vcd -o build/onda.json
#   python3 tools/vcd2json.py build/onda-mux_tb.vcd        # imprime en stdout
#
# Tambien se puede importar:
#   from tools.vcd2json import parse_vcd
#
# El formato de salida es:
#   {
#     "timescale": {"value": 1, "unit": "ps"},
#     "max_time": 2340,
#     "signals": [{"id": "!", "name": "clk", "width": 1, "scope": "mux_tb"}],
#     "transitions": [{"time": 0, "changes": [{"id": "!", "value": "0"}]}]
#   }
#Los tiempos estan expresados en la unidad del timescale del VCD.
# ============================================================================

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _leer_keyword(lineas: list[str], i: int) -> tuple[str, list[str], int]:
    """Lee un bloque $palabra ... $end, que puede ocupar varias lineas."""
    trozos = lineas[i].split()
    palabra = trozos[0].lstrip("$")
    while "$end" not in trozos:
        i += 1
        if i >= len(lineas):
            break
        trozos += lineas[i].split()
    cuerpo = trozos[1:]
    if cuerpo and cuerpo[-1] == "$end":
        cuerpo = cuerpo[:-1]
    return palabra, cuerpo, i + 1


def parse_vcd(texto: str) -> dict:
    """Parsea el contenido de un VCD y devuelve el diccionario descrito arriba."""
    lineas = texto.splitlines()
    timescale = {"value": 1, "unit": "ps"}
    senales: dict[str, dict] = {}
    transiciones: list[dict] = []
    scopes: list[str] = []
    tiempo = 0
    i = 0

    while i < len(lineas):
        linea = lineas[i].strip()
        if not linea:
            i += 1
            continue

        if linea.startswith("$"):
            palabra, cuerpo, i = _leer_keyword(lineas, i)
            if palabra == "date" or palabra == "version" or palabra == "comment":
                pass
            elif palabra == "timescale" and len(cuerpo) >= 2:
                try:
                    valor = int(cuerpo[0])
                except ValueError:
                    valor = 1
                timescale = {"value": valor, "unit": cuerpo[1]}
            elif palabra == "scope":
                scopes.append(cuerpo[1] if len(cuerpo) > 1 else (cuerpo[0] if cuerpo else "?"))
            elif palabra == "upscope":
                if scopes:
                    scopes.pop()
            elif palabra == "var" and len(cuerpo) >= 4:
                tipo, ancho, ident, referencia = cuerpo[0], cuerpo[1], cuerpo[2], cuerpo[3]
                try:
                    ancho = int(ancho)
                except ValueError:
                    ancho = 1
                senales[ident] = {
                    "id": ident,
                    "name": referencia,
                    "width": ancho,
                    "type": tipo,
                    "scope": "/".join(scopes),
                }
            # enddefinitions: se deja de leer cabecera implicitamente
            continue

        if linea.startswith("#"):
            try:
                tiempo = int(linea[1:])
            except ValueError:
                pass
            i += 1
            continue

        cambios: list[dict] = []
        if linea[0] in "01xXzZ":
            ident = linea[1:].strip()
            if ident in senales:
                cambios.append({"id": ident, "value": linea[0].lower()})
        elif linea[0] in "bBrR":
            partes = linea.split()
            if len(partes) >= 2:
                valor = partes[0][1:]
                ident = partes[-1]
                if ident in senales:
                    cambios.append({"id": ident, "value": valor.lower()})

        if cambios:
            transiciones.append({"time": tiempo, "changes": cambios})
        i += 1

    return {
        "timescale": timescale,
        "max_time": max((t["time"] for t in transiciones), default=0),
        "signals": list(senales.values()),
        "transitions": transiciones,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Convierte un VCD de GHDL a JSON")
    ap.add_argument("vcd", type=Path, help="fichero .vcd de entrada")
    ap.add_argument("-o", "--output", type=Path, help="fichero .json de salida (por defecto stdout)")
    args = ap.parse_args(argv)

    try:
        texto = args.vcd.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"vcd2json: no se pudo leer {args.vcd}: {exc}", file=sys.stderr)
        return 1

    datos = parse_vcd(texto)
    cadena = json.dumps(datos, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(cadena + "\n", encoding="utf-8")
        print(f"vcd2json: {len(datos['signals'])} señales, "
              f"{len(datos['transitions'])} cambios -> {args.output}")
    else:
        print(cadena)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
