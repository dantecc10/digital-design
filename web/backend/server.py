#!/usr/bin/env python3
# ============================================================================
# server.py - Backend del simulador visual de prácticas
# ============================================================================
#
# Sirve el frontend compilado (web/dist) y una API minima que:
#   * lee los practica.json para construir la interfaz,
#   * lanza GHDL a traves del Makefile comun (el mismo que usa `make test`),
#   * convierte el VCD resultante a JSON con tools/vcd2json.py.
#
# No hay dependencias externas: solo la libreria estandar de Python. El
# frontend se construye con npm (React + Vite) y se sirve desde aqui.
#
#   python3 web/backend/server.py [--port 8000]
# ============================================================================

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tools"))
from vcd2json import parse_vcd  # noqa: E402

PRACTICAS_DIR = REPO_ROOT / "practicas"
DIST_DIR = REPO_ROOT / "web" / "dist"

MAX_GENERICO = 10_000_000
TIMEOUT_SIM = 180


# ---------------------------------------------------------------------------
# Manifiestos
# ---------------------------------------------------------------------------
def cargar_manifiestos() -> list[dict]:
    manifiestos = []
    for ruta in sorted(PRACTICAS_DIR.glob("*/practica.json")):
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        datos["_directorio"] = ruta.parent.name
        manifiestos.append(datos)
    manifiestos.sort(key=lambda m: (m.get("orden", 999), m["id"]))
    return manifiestos


def buscar_manifiesto(ident: str) -> dict | None:
    for manifiesto in cargar_manifiestos():
        if manifiesto["id"] == ident:
            return manifiesto
    return None


# ---------------------------------------------------------------------------
# Simulacion
# ---------------------------------------------------------------------------
def ejecutar_simulacion(cuerpo: dict) -> tuple[dict, int]:
    ident = cuerpo.get("practica", "")
    manifiesto = buscar_manifiesto(ident)
    if manifiesto is None:
        return {"error": f"Practica desconocida: {ident!r}"}, 404

    directorio = PRACTICAS_DIR / manifiesto["_directorio"]
    tbs = manifiesto.get("testbenches", [])
    nombre_tb = cuerpo.get("testbench") or (tbs[0]["archivo"] if tbs else None)
    tb = next((t for t in tbs if t.get("archivo") == nombre_tb), None)
    if tb is None:
        return {"error": f"Testbench no declarado en el manifiesto: {nombre_tb!r}"}, 400

    generics_entrada = cuerpo.get("generics", {})
    if not isinstance(generics_entrada, dict):
        return {"error": "'generics' debe ser un objeto"}, 400

    permitidos = tb.get("generics", [])
    generics: dict[str, int] = {}
    for clave, valor in generics_entrada.items():
        if clave not in permitidos:
            return {"error": f"Generic '{clave}' no es configurable en {nombre_tb}"}, 400
        try:
            numero = int(valor)
        except (TypeError, ValueError):
            return {"error": f"Generic '{clave}' debe ser un entero"}, 400
        if not 1 <= numero <= MAX_GENERICO:
            return {"error": f"Generic '{clave}' fuera de rango (1..{MAX_GENERICO})"}, 400
        generics[clave] = numero

    argumentos = [
        "make", "--no-print-directory", "-C", str(directorio),
        "sim", f"TB={nombre_tb}", "FORCE_SIM=1",
    ]
    if generics:
        opciones = " ".join(f"-g{clave}={valor}" for clave, valor in generics.items())
        argumentos.append(f"SIM_ARGS={opciones}")

    try:
        proceso = subprocess.run(
            argumentos,
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SIM,
        )
        salida = (proceso.stdout or "") + (proceso.stderr or "")
        codigo = proceso.returncode
    except subprocess.TimeoutExpired:
        return {"error": f"La simulacion tardo mas de {TIMEOUT_SIM} s"}, 504
    except OSError as exc:
        return {"error": f"No se pudo lanzar GHDL: {exc}"}, 500

    vcd_path = directorio / "build" / f"onda-{Path(nombre_tb).stem}.vcd"
    onda = None
    if vcd_path.is_file():
        try:
            onda = parse_vcd(vcd_path.read_text(encoding="utf-8", errors="replace"))
        except Exception as exc:  # noqa: BLE001 - un VCD roto no debe tumbar la API
            salida += f"\n[visor] No se pudo interpretar el VCD: {exc}\n"

    return {
        "ok": codigo == 0,
        "practica": ident,
        "testbench": nombre_tb,
        "generics": generics,
        "log": salida,
        "onda": onda,
        "comando": " ".join(argumentos),
    }, 200


def estado_salud() -> dict:
    def version(comando: list[str]) -> str:
        try:
            resultado = subprocess.run(
                [str(REPO_ROOT / "tools" / "env" / "run.sh"), *comando],
                cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=90,
            )
            return (resultado.stdout or resultado.stderr).strip().splitlines()[0]
        except Exception:  # noqa: BLE001
            return "no disponible"

    return {
        "ghdl": version(["ghdl", "--version"]),
        "yosys": version(["yosys", "-V"]),
        "practicas": len(cargar_manifiestos()),
        "repositorio": str(REPO_ROOT),
    }


# ---------------------------------------------------------------------------
# Servidor HTTP
# ---------------------------------------------------------------------------
class Manejador(BaseHTTPRequestHandler):
    server_version = "SimuladorPracticas/1.0"

    def log_message(self, formato: str, *args) -> None:
        print(f"[api] {self.address_string()} - {formato % args}")

    def _json(self, datos, estado: int = 200) -> None:
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _archivo(self, ruta: Path) -> None:
        if not ruta.is_file():
            self.send_error(404, "No encontrado")
            return
        sufijos = {
            ".html": "text/html; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".svg": "image/svg+xml",
            ".json": "application/json; charset=utf-8",
            ".png": "image/png",
            ".ico": "image/x-icon",
        }
        contenido = ruta.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", sufijos.get(ruta.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(contenido)))
        self.end_headers()
        self.wfile.write(contenido)

    def do_GET(self) -> None:  # noqa: N802
        ruta = urlparse(self.path).path

        if ruta == "/api/health":
            self._json(estado_salud())
            return
        if ruta == "/api/practicas":
            self._json({"practicas": cargar_manifiestos()})
            return
        if ruta.startswith("/api/practicas/"):
            ident = unquote(ruta[len("/api/practicas/"):])
            manifiesto = buscar_manifiesto(ident)
            if manifiesto is None:
                self._json({"error": "Practica no encontrada"}, 404)
                return
            readme = PRACTICAS_DIR / manifiesto["_directorio"] / "README.md"
            manifiesto["readme"] = readme.read_text(encoding="utf-8") if readme.is_file() else ""
            self._json(manifiesto)
            return
        if ruta.startswith("/api/"):
            self._json({"error": "Ruta de API desconocida"}, 404)
            return

        # Static: se sirve web/dist. Cualquier ruta sin extension cae en index.html.
        relativo = unquote(ruta).lstrip("/") or "index.html"
        destino = (DIST_DIR / relativo).resolve()
        if not str(destino).startswith(str(DIST_DIR.resolve())):
            self.send_error(403, "Acceso denegado")
            return
        if destino.is_file():
            self._archivo(destino)
        elif (DIST_DIR / "index.html").is_file():
            self._archivo(DIST_DIR / "index.html")
        else:
            self.send_error(404, "Frontend no compilado; ejecuta npm run build")

    def do_POST(self) -> None:  # noqa: N802
        ruta = urlparse(self.path).path
        if ruta != "/api/simular":
            self._json({"error": "Ruta de API desconocida"}, 404)
            return
        try:
            longitud = int(self.headers.get("Content-Length", 0))
            cuerpo = json.loads(self.rfile.read(longitud) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self._json({"error": "JSON invalido"}, 400)
            return
        datos, estado = ejecutar_simulacion(cuerpo if isinstance(cuerpo, dict) else {})
        self._json(datos, estado)


def main() -> None:
    ap = argparse.ArgumentParser(description="Servidor del simulador de practicas")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()
    servidor = ThreadingHTTPServer((args.host, args.port), Manejador)
    print(f"Simulador de practicas en http://{args.host}:{args.port}")
    print(f"Repositorio: {REPO_ROOT}")
    print(f"Frontend:    {DIST_DIR}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
