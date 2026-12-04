#!/usr/bin/env python3
"""
Genera los diagramas progresivos de montaje del decodificador BCD -> 7 segmentos.

Cada paso muestra el circuito con lo ya cableado atenuado y el paso actual a
color, para armar el protoboard sin perderse. Salida: project/pasos/.

    paso_1.svg/.png ... paso_7.svg/.png

Uso:
    python3 project/generar_pasos.py            # SVG + PNG (si hay inkscape)
    make pasos                                  # desde la raiz del repo
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "pasos"
ANCHO_PNG = 2400


def _cargar_generador():
    ruta = AQUI / "generar_mapa_protoboard.py"
    spec = importlib.util.spec_from_file_location("generar_mapa_protoboard", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def main() -> int:
    gen = _cargar_generador()
    SALIDA.mkdir(parents=True, exist_ok=True)

    inkscape = shutil.which("inkscape")
    for numero, titulo, _tareas in gen.PASOS_MONTAJE:
        svg = SALIDA / f"paso_{numero}.svg"
        gen.build(paso_max=numero).save(svg)
        print(f"Generado: {svg}")

        png = SALIDA / f"paso_{numero}.png"
        if inkscape:
            subprocess.run(
                [inkscape, str(svg), f"--export-filename={png}",
                 f"--export-width={ANCHO_PNG}"],
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            print(f"Generado: {png}")
        else:
            print(f"(sin inkscape: no se genero {png.name}; el SVG sirve igual)")

    print(f"\nPasos en {SALIDA} · Guia: {AQUI / 'assembling-guide.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
