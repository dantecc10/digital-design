#!/usr/bin/env python3
# ============================================================================
# validar_manifiestos.py - Comprueba la forma de practicas/*/practica.json
# ============================================================================
#
# El manifiesto es el contrato entre una practica y el simulador visual:
# describe entidad, generics, puertos y testbenches sin necesidad de parsear
# VHDL. Si un campo obligatorio falta o tiene el tipo equivocado, el visor
# no podia construir la interfaz.
#
# Uso: python3 tools/ci/validar_manifiestos.py
# ============================================================================

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PRACTICAS = REPO_ROOT / "practicas"

CAMPOS_OBLIGATORIOS = {
    "id": str,
    "titulo": str,
    "tema": str,
    "objetivo": str,
    "top": str,
    "generics": list,
    "puertos": list,
    "testbenches": list,
}
CAMPOS_OPCIONALES = {
    "orden": int,
    "dificultad": str,
    "bibliografia": list,
    "descripcion": str,
}
DIRECCIONES = {"in", "out", "inout"}


def validar(ruta: Path) -> list[str]:
    errores: list[str] = []
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{ruta}: no se pudo leer/parsear: {exc}"]

    if not isinstance(datos, dict):
        return [f"{ruta}: la raiz debe ser un objeto JSON"]

    for campo, tipo in CAMPOS_OBLIGATORIOS.items():
        if campo not in datos:
            errores.append(f"{ruta}: falta el campo obligatorio '{campo}'")
        elif not isinstance(datos[campo], tipo):
            errores.append(f"{ruta}: '{campo}' debe ser {tipo.__name__}")

    for campo, tipo in CAMPOS_OPCIONALES.items():
        if campo in datos and not isinstance(datos[campo], tipo):
            errores.append(f"{ruta}: '{campo}' debe ser {tipo.__name__}")

    if datos.get("id") != ruta.parent.name:
        errores.append(f"{ruta}: 'id' ({datos.get('id')}) debe coincidir con el nombre de la carpeta")

    for g in datos.get("generics", []):
        if not isinstance(g, dict):
            errores.append(f"{ruta}: cada generic debe ser un objeto")
            continue
        for campo in ("nombre", "tipo", "valor"):
            if campo not in g:
                errores.append(f"{ruta}: generic sin '{campo}': {g}")

    for p in datos.get("puertos", []):
        if not isinstance(p, dict):
            errores.append(f"{ruta}: cada puerto debe ser un objeto")
            continue
        for campo in ("nombre", "direccion", "ancho"):
            if campo not in p:
                errores.append(f"{ruta}: puerto sin '{campo}': {p}")
        if p.get("direccion") not in DIRECCIONES:
            errores.append(f"{ruta}: direccion de puerto invalida: {p.get('direccion')}")
        if not isinstance(p.get("ancho"), int) or p.get("ancho", 0) < 1:
            errores.append(f"{ruta}: ancho de puerto invalido: {p.get('ancho')}")

    for tb in datos.get("testbenches", []):
        if not isinstance(tb, dict):
            errores.append(f"{ruta}: cada testbench debe ser un objeto")
            continue
        for campo in ("archivo", "top"):
            if campo not in tb:
                errores.append(f"{ruta}: testbench sin '{campo}': {tb}")
        archivo = ruta.parent / tb.get("archivo", "")
        if not archivo.is_file():
            errores.append(f"{ruta}: no existe el testbench {tb.get('archivo')}")

    return errores


def main() -> int:
    manifiestos = sorted(PRACTICAS.glob("*/practica.json"))
    if not manifiestos:
        print("validar_manifiestos: no se encontro ningun practica.json", file=sys.stderr)
        return 2

    todos: list[str] = []
    for ruta in manifiestos:
        errores = validar(ruta)
        if errores:
            todos.extend(errores)
        else:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
            print(f"OK  {ruta.parent.name:<22} {datos['top']:<20} "
                  f"{len(datos['puertos'])} puertos, {len(datos['testbenches'])} testbenches")

    if todos:
        print("\nERRORES:")
        for error in todos:
            print(f"  - {error}")
        return 1
    print(f"\n{len(manifiestos)} manifiestos validos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
