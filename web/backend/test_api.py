#!/usr/bin/env python3
# ============================================================================
# test_api.py - Pruebas de humo de la API del simulador visual
# ============================================================================

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
PUERTO = 8765
BASE = f"http://127.0.0.1:{PUERTO}"


def pedir(ruta: str, cuerpo: dict | None = None) -> dict:
    datos = None
    cabeceras = {}
    if cuerpo is not None:
        datos = json.dumps(cuerpo).encode("utf-8")
        cabeceras["Content-Type"] = "application/json"
    peticion = urllib.request.Request(BASE + ruta, data=datos, headers=cabeceras)
    with urllib.request.urlopen(peticion, timeout=200) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


def esperar_servidor() -> bool:
    for _ in range(40):
        try:
            pedir("/api/health")
            return True
        except (urllib.error.URLError, OSError):
            time.sleep(0.25)
    return False


def comprobar(nombre: str, condicion: bool) -> None:
    print(f"  {'OK  ' if condicion else 'FALLO'}  {nombre}")
    if not condicion:
        raise SystemExit(1)


def main() -> int:
    temporal = tempfile.NamedTemporaryFile(prefix="esp-datos-", suffix=".jsonl", delete=False)
    temporal.close()
    entorno = dict(os.environ, ESP_DATOS=temporal.name, ESP_TOKEN="")
    servidor = subprocess.Popen(
        [sys.executable, str(WEB / "backend" / "server.py"), "--port", str(PUERTO)],
        cwd=str(WEB), env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        if not esperar_servidor():
            print("El backend no arranco", file=sys.stderr)
            return 1

        salud = pedir("/api/health")
        comprobar("health devuelve prácticas", salud["practicas"] >= 5)
        comprobar("health detecta GHDL", "GHDL" in salud["ghdl"].upper())

        lista = pedir("/api/practicas")["practicas"]
        ids = [p["id"] for p in lista]
        comprobar("lista incluye p01..p09", all(any(i.startswith(f"p0{n}") for i in ids) for n in range(1, 10)))

        detalle = pedir("/api/practicas/p07_flipflops")
        comprobar("detalle trae puertos", len(detalle["puertos"]) == 3)
        comprobar("detalle trae README", "Flip-flops" in detalle["readme"])

        resultado = pedir("/api/simular", {
            "practica": "p06_multiplexor",
            "testbench": "mux4_1_tb.vhd",
            "generics": {},
        })
        comprobar("simulación p06 correcta", resultado["ok"] is True)
        comprobar("simulación devuelve onda", len(resultado["onda"]["signals"]) >= 2)
        comprobar("simulación devuelve log", "PASS" in resultado["log"].upper() or "OK" in resultado["log"].upper())

        con_generics = pedir("/api/simular", {
            "practica": "p07_flipflops",
            "testbench": "banco_ff_tb.vhd",
            "generics": {"DIVISOR": 3},
        })
        comprobar("simulación con genérico correcta", con_generics["ok"] is True)
        comprobar("genérico aparece en el comando", "-gDIVISOR=3" in con_generics["comando"])

        try:
            pedir("/api/simular", {
                "practica": "p07_flipflops",
                "testbench": "banco_ff_tb.vhd",
                "generics": {"DIVISOR": 1, "INVENTADO": 2},
            })
            comprobar("rechaza genérico inventado", False)
        except urllib.error.HTTPError as exc:
            comprobar("rechaza genérico inventado", exc.code == 400)

        # --- Proyecto ESP32: lecturas del decodificador ---
        config = pedir("/api/esp/config")
        comprobar("config ESP32 expone 10 digitos", len(config["digitos"]) == 10)

        cero = pedir("/api/esp/lectura", {
            "dispositivo": "test",
            "segmentos": {"A": 1, "B": 1, "C": 1, "D": 1, "E": 1, "F": 1, "G": 0},
            "dip": {"D": 0, "C": 0, "B": 0, "A": 0},
        })
        comprobar("lectura de digito 0 valida", cero["ok"] and cero["digito"] == 0 and cero["valido"])

        cinco = pedir("/api/esp/lectura", {
            "segmentos": {"A": 1, "B": 0, "C": 1, "D": 1, "E": 0, "F": 1, "G": 1},
            "dip": {"D": 0, "C": 1, "B": 0, "A": 1},
        })
        comprobar("lectura de digito 5 valida", cinco["digito"] == 5)
        comprobar("DIP se guarda", cinco["dip"] == {"D": 0, "C": 1, "B": 0, "A": 1})

        try:
            pedir("/api/esp/lectura", {"segmentos": {"A": 1, "B": 0}})
            comprobar("rechaza segmentos incompletos", False)
        except urllib.error.HTTPError as exc:
            comprobar("rechaza segmentos incompletos", exc.code == 400)

        hist = pedir("/api/esp/historico?n=10")
        comprobar("historial acumula lecturas", hist["total"] == 2 and len(hist["historial"]) == 2)

        limpio = pedir("/api/esp/limpiar", {})
        comprobar("limpiar historial", limpio["total"] == 0)

        raro = pedir("/api/esp/lectura", {
            "segmentos": {"A": 1, "B": 0, "C": 0, "D": 0, "E": 0, "F": 0, "G": 0},
            "digito": -1,
        })
        comprobar("patron no valido se guarda", raro["valido"] is False and raro["digito"] is None)

        # --- Montaje por pasos ---
        pasos = pedir("/api/pasos")["pasos"]
        comprobar("7 pasos de montaje", len(pasos) == 7)
        comprobar("cada paso trae titulo y tareas",
                  bool(pasos[0]["titulo"]) and len(pasos[0]["tareas"]) > 0)
        with urllib.request.urlopen(BASE + "/pasos/paso_1.svg", timeout=20) as respuesta:
            comprobar("paso 1 sirve SVG",
                      respuesta.status == 200 and "image/svg+xml" in respuesta.headers.get("Content-Type", ""))

        print("\nTodas las pruebas de la API pasan")
        return 0
    finally:
        servidor.terminate()
        try:
            servidor.wait(timeout=5)
        except subprocess.TimeoutExpired:
            servidor.kill()
        try:
            os.unlink(temporal.name)
        except OSError:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
