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
import importlib.util
import json
import os
import re
import smtplib
import subprocess
import sys
import threading
import time
from collections import deque
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formataddr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tools"))
from vcd2json import parse_vcd  # noqa: E402

PRACTICAS_DIR = REPO_ROOT / "practicas"
DIST_DIR = REPO_ROOT / "web" / "dist"

MAX_GENERICO = 10_000_000
TIMEOUT_SIM = 180

# ---------------------------------------------------------------------------
# Lecturas de la ESP32 (proyecto decodificador BCD -> 7 segmentos)
# ---------------------------------------------------------------------------
# Segmentos encendidos (A..G, 1 = encendido) -> digito. Catodo comun.
DIGITOS: dict[tuple[int, ...], int] = {
    (1, 1, 1, 1, 1, 1, 0): 0,
    (0, 1, 1, 0, 0, 0, 0): 1,
    (1, 1, 0, 1, 1, 0, 1): 2,
    (1, 1, 1, 1, 0, 0, 1): 3,
    (0, 1, 1, 0, 0, 1, 1): 4,
    (1, 0, 1, 1, 0, 1, 1): 5,
    (1, 0, 1, 1, 1, 1, 1): 6,
    (1, 1, 1, 0, 0, 0, 0): 7,
    (1, 1, 1, 1, 1, 1, 1): 8,
    (1, 1, 1, 1, 0, 1, 1): 9,
}
SEGMENTOS = ("A", "B", "C", "D", "E", "F", "G")
DIP_ORDEN = ("D", "C", "B", "A")


# ---------------------------------------------------------------------------
# Almacen de lecturas (memoria + JSONL)
# ---------------------------------------------------------------------------
class AlmacenLecturas:
    """Ultima lectura + historial en memoria, con volcado opcional a JSONL."""

    def __init__(self, ruta: Path | None, max_historial: int = 500):
        self.ruta = ruta
        self.max = max_historial
        self.historial: deque[dict] = deque(maxlen=max_historial)
        self.total = 0
        self.ultima: dict | None = None
        self._lock = threading.Lock()
        self._cargar()

    def _cargar(self) -> None:
        if self.ruta is None or not self.ruta.is_file():
            return
        try:
            lineas = self.ruta.read_text(encoding="utf-8").splitlines()
        except OSError:
            return
        for linea in lineas[-self.max:]:
            try:
                self.historial.append(json.loads(linea))
            except json.JSONDecodeError:
                continue
        self.total = len(self.historial)

    def registrar(self, lectura: dict) -> dict:
        with self._lock:
            self.total += 1
            lectura = dict(lectura)
            lectura["indice"] = self.total
            self.ultima = lectura
            self.historial.append(lectura)
            self._persistir(lectura)
            return lectura

    def _persistir(self, lectura: dict) -> None:
        if self.ruta is None:
            return
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            with self.ruta.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(lectura, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def limpiar(self) -> None:
        with self._lock:
            self.historial.clear()
            self.ultima = None
            self.total = 0
            if self.ruta is not None and self.ruta.is_file():
                try:
                    self.ruta.unlink()
                except OSError:
                    pass

    def estado(self) -> dict:
        with self._lock:
            return {
                "total": self.total,
                "ultima": self.ultima,
                "historial": list(self.historial)[-50:],
            }

    def historico(self, n: int) -> list[dict]:
        with self._lock:
            return list(self.historial)[-n:][::-1]


RUTA_DATOS = Path(os.environ["ESP_DATOS"]) if os.environ.get("ESP_DATOS") else REPO_ROOT / "project" / "esp32" / "datos.jsonl"
ALMACEN = AlmacenLecturas(RUTA_DATOS)
ESP_TOKEN = os.environ.get("ESP_TOKEN", "")

# ---------------------------------------------------------------------------
# Notificaciones por correo: digito 5 y digito 6
# ---------------------------------------------------------------------------
# Las credenciales SMTP se leen del entorno (en el servidor, de un archivo
# .env.smtp con permisos 600 que NO se versiona). Si SMTP_HOST esta vacio,
# el aviso se omite silenciosamente y la API sigue funcionando igual.
CORREO_DESTINATARIOS = {
    5: os.environ.get("CORREO_DIGITO_5", "isracuahutle5@gmail.com"),
    6: os.environ.get("CORREO_DIGITO_6", "dantecc10@gmail.com"),
}
try:
    CORREO_COOLDOWN_S = max(0, int(os.environ.get("CORREO_COOLDOWN_S", "300")))
except ValueError:
    CORREO_COOLDOWN_S = 300
SMTP_HOST = os.environ.get("SMTP_HOST", "")
try:
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587") or 587)
except ValueError:
    SMTP_PORT = 587
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
SMTP_FROM_EMAIL = os.environ.get("SMTP_FROM_EMAIL", SMTP_USER or "noreply@localhost")
SMTP_FROM_NAME = os.environ.get("SMTP_FROM_NAME", "Diseno Digital")
_correo_lock = threading.Lock()
_ultimo_correo: dict[int, float] = {}


def correo_config() -> dict:
    """Estado de la configuracion de correo (sin revelar la password)."""
    with _correo_lock:
        ultimos = {str(d): datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")
                   for d, t in _ultimo_correo.items()}
    return {
        "habilitado": bool(SMTP_HOST),
        "smtp_host": SMTP_HOST or None,
        "smtp_puerto": SMTP_PORT,
        "remitente": SMTP_FROM_EMAIL,
        "destinatarios": CORREO_DESTINATARIOS,
        "cooldown_s": CORREO_COOLDOWN_S,
        "ultimos_intentos": ultimos,
    }


def enviar_correo(digito: int, lectura: dict) -> None:
    """Envia el aviso. Se llama en un hilo aparte para no frenar la API."""
    destino = CORREO_DESTINATARIOS.get(digito)
    if not destino or not SMTP_HOST:
        return
    mensaje = EmailMessage()
    mensaje["Subject"] = f"Decodificador 7 segmentos - digitos {digito}"
    mensaje["From"] = formataddr((SMTP_FROM_NAME, SMTP_FROM_EMAIL))
    mensaje["To"] = destino
    mensaje.set_content(
        f"Se ha recibido la lectura con el digito {digito}.\n\n"
        f"Dispositivo: {lectura.get('dispositivo', 'desconocido')}\n"
        f"Fecha: {lectura.get('timestamp', _ahora())}\n"
        f"Segmentos: {lectura.get('segmentos', {})}\n"
        f"DIP: {lectura.get('dip', {})}\n"
        f"Valido: {lectura.get('valido')}\n"
        f"RSSI: {lectura.get('rssi')}\n\n"
        f"Origen: {lectura.get('dispositivo')} -> {CORREO_DESTINATARIOS[digito]}\n"
    )
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as smtp:
            smtp.starttls()
            if SMTP_USER:
                smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(mensaje)
        print(f"[correo] aviso del digito {digito} enviado a {destino}", flush=True)
    except Exception as exc:  # noqa: BLE001 - un fallo de SMTP no tumba la API
        print(f"[correo] ERROR al enviar a {destino}: {exc}", flush=True)


def notificar_si_corresponde(lectura: dict) -> None:
    """Avisa solo en 5/6, como maximo una vez por cooldown y digito."""
    digito = lectura.get("digito")
    if digito not in CORREO_DESTINATARIOS:
        return
    ahora = time.time()   # epoch real: sirve para el cooldown y para mostrarlo
    with _correo_lock:
        anterior = _ultimo_correo.get(digito, 0.0)
        if ahora - anterior < CORREO_COOLDOWN_S:
            return
        _ultimo_correo[digito] = ahora
    threading.Thread(target=enviar_correo, args=(digito, lectura),
                     daemon=True).start()

# Diagramas progresivos de montaje (project/pasos/)
PASOS_DIR = REPO_ROOT / "project" / "pasos"
_PASOS_CACHE = None


def cargar_pasos() -> list:
    """Carga la lista de pasos desde el generador del mapa (cacheada)."""
    global _PASOS_CACHE
    if _PASOS_CACHE is None:
        spec = importlib.util.spec_from_file_location(
            "generar_mapa_protoboard", REPO_ROOT / "project" / "generar_mapa_protoboard.py")
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        _PASOS_CACHE = modulo.PASOS_MONTAJE
    return _PASOS_CACHE


def _ahora() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _binarios(valor, claves) -> dict | None:
    if not isinstance(valor, dict):
        return None
    out = {}
    for c in claves:
        v = valor.get(c)
        if isinstance(v, bool):
            out[c] = int(v)
        elif isinstance(v, int) and v in (0, 1):
            out[c] = v
        else:
            return None
    return out


def validar_lectura(cuerpo) -> tuple[dict | None, str | None]:
    """Valida y normaliza una lectura de la ESP32."""
    if not isinstance(cuerpo, dict):
        return None, "El cuerpo debe ser un objeto JSON"

    seg = _binarios(cuerpo.get("segmentos"), SEGMENTOS)
    if seg is None:
        return None, "'segmentos' debe traer A..G con 0/1"

    dip = {c: 0 for c in DIP_ORDEN}
    if cuerpo.get("dip") is not None:
        dip_in = _binarios(cuerpo["dip"], DIP_ORDEN)
        if dip_in is None:
            return None, "'dip' debe traer D,C,B,A con 0/1"
        dip = dip_in

    digito = DIGITOS.get(tuple(seg[s] for s in SEGMENTOS))

    dispositivo = cuerpo.get("dispositivo", "esp32")
    if not isinstance(dispositivo, str) or not dispositivo.strip():
        dispositivo = "esp32"
    dispositivo = dispositivo.strip()[:60]

    rssi = cuerpo.get("rssi")
    if isinstance(rssi, bool) or not isinstance(rssi, (int, float)):
        rssi = None
    else:
        rssi = int(rssi)

    ts = cuerpo.get("timestamp") or _ahora()
    if not isinstance(ts, str) or not ts.strip():
        ts = _ahora()

    lectura = {
        "timestamp": ts.strip()[:40],
        "dispositivo": dispositivo,
        "segmentos": seg,
        "dip": dip,
        "digito": digito,
        "valido": digito is not None,
        "rssi": rssi,
    }

    if cuerpo.get("digito") is not None:
        try:
            d_esp = int(cuerpo["digito"])
        except (TypeError, ValueError):
            return None, "'digito' debe ser un entero"
        if not -1 <= d_esp <= 9:
            return None, "'digito' fuera de rango (-1..9; -1 = patron no valido)"
        if d_esp != digito:
            lectura["digito_esp"] = d_esp
            lectura["valido"] = False

    return lectura, None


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
            ".md": "text/markdown; charset=utf-8",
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
        if ruta == "/api/esp/estado":
            self._json(ALMACEN.estado())
            return
        if ruta == "/api/esp/historico":
            try:
                n = int(parse_qs(urlparse(self.path).query).get("n", ["50"])[0])
            except (TypeError, ValueError):
                n = 50
            n = max(1, min(n, ALMACEN.max))
            self._json({"total": ALMACEN.total, "historial": ALMACEN.historico(n)})
            return
        if ruta == "/api/esp/config":
            self._json({
                "segmentos": list(SEGMENTOS),
                "dip": list(DIP_ORDEN),
                "digitos": [
                    {"digito": d, "segmentos": dict(zip(SEGMENTOS, patron))}
                    for patron, d in DIGITOS.items()
                ],
                "token_requerido": bool(ESP_TOKEN),
                "max_historial": ALMACEN.max,
            })
            return
        if ruta == "/api/correo/config":
            self._json(correo_config())
            return
        if ruta == "/api/pasos":
            pasos = [
                {"numero": n, "titulo": t, "tareas": list(tareas),
                 "svg": f"/pasos/paso_{n}.svg", "png": f"/pasos/paso_{n}.png"}
                for n, t, tareas in cargar_pasos()
            ]
            self._json({"pasos": pasos})
            return
        if ruta.startswith("/api/"):
            self._json({"error": "Ruta de API desconocida"}, 404)
            return
        if ruta.startswith("/pasos/"):
            nombre = unquote(ruta[len("/pasos/"):])
            destino = (PASOS_DIR / nombre).resolve()
            if not str(destino).startswith(str(PASOS_DIR.resolve())) or not destino.is_file():
                self.send_error(404, "No encontrado")
                return
            self._archivo(destino)
            return
        if ruta.startswith("/proyecto/"):
            nombre = unquote(ruta[len("/proyecto/"):])
            base = (REPO_ROOT / "project").resolve()
            destino = (base / nombre).resolve()
            if not str(destino).startswith(str(base)) or not destino.is_file():
                self.send_error(404, "No encontrado")
                return
            self._archivo(destino)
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

    def _cuerpo_json(self) -> tuple[object, str | None]:
        try:
            longitud = int(self.headers.get("Content-Length", 0))
            cuerpo = json.loads(self.rfile.read(longitud) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return None, "JSON invalido"
        return cuerpo, None

    def do_POST(self) -> None:  # noqa: N802
        ruta = urlparse(self.path).path

        if ruta == "/api/esp/lectura":
            if ESP_TOKEN and self.headers.get("X-ESP-Token", "") != ESP_TOKEN:
                self._json({"error": "Token invalido"}, 401)
                return
            cuerpo, error = self._cuerpo_json()
            if error:
                self._json({"error": error}, 400)
                return
            lectura, error = validar_lectura(cuerpo)
            if error:
                self._json({"error": error}, 400)
                return
            guardada = ALMACEN.registrar(lectura)
            notificar_si_corresponde(guardada)
            print(f"[esp] lectura #{guardada['indice']}: digito={guardada['digito']} "
                  f"segmentos={guardada['segmentos']} rssi={guardada['rssi']}")
            self._json({"ok": True, **guardada})
            return

        if ruta == "/api/esp/limpiar":
            ALMACEN.limpiar()
            self._json({"ok": True, "total": 0})
            return

        if ruta != "/api/simular":
            self._json({"error": "Ruta de API desconocida"}, 404)
            return

        cuerpo, error = self._cuerpo_json()
        if error:
            self._json({"error": error}, 400)
            return
        datos, estado = ejecutar_simulacion(cuerpo if isinstance(cuerpo, dict) else {})
        self._json(datos, estado)


def main() -> None:
    global ALMACEN
    ap = argparse.ArgumentParser(description="Servidor del simulador de practicas")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1",
                    help="0.0.0.0 para que la ESP32 (otro equipo de la red) pueda enviar lecturas")
    ap.add_argument("--datos", default=str(RUTA_DATOS),
                    help="archivo JSONL donde se guardan las lecturas de la ESP32")
    args = ap.parse_args()

    if args.datos != str(RUTA_DATOS):
        ALMACEN = AlmacenLecturas(Path(args.datos))

    servidor = ThreadingHTTPServer((args.host, args.port), Manejador)
    print(f"Simulador de practicas en http://{args.host}:{args.port}")
    print(f"Repositorio: {REPO_ROOT}")
    print(f"Frontend:    {DIST_DIR}")
    print(f"Lecturas ESP32: {ALMACEN.ruta} (token {'configurado' if ESP_TOKEN else 'sin configurar'})")
    print(f"Correo:     {'habilitado' if SMTP_HOST else 'desactivado'} "
          f"(5 -> {CORREO_DESTINATARIOS[5]}, 6 -> {CORREO_DESTINATARIOS[6]}, "
          f"cooldown {CORREO_COOLDOWN_S}s)", flush=True)
    if args.host in ("0.0.0.0", "::"):
        print("ATENCION: escuchando en toda la red. Define ESP_TOKEN para proteger /api/esp/lectura.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
