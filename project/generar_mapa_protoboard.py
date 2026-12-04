#!/usr/bin/env python3
"""
Genera el mapa fisico de protoboard (estilo Tinkercad breadboard view) del
decodificador BCD -> 7 segmentos con 74LS + ESP32.

Fuente de verdad: project/context2.txt y project/esquematico_conexiones.md.
La ubicacion de los componentes es ORIENTATIVA (el guia no fija filas ni
columnas); todas las conexiones estan verificadas pin a pin por netlist.

Salida: project/mapa_protoboard.svg
   No requiere dependencias externas (solo stdlib de Python).

Uso:
    python project/generar_mapa_protoboard.py
"""

import base64
from pathlib import Path

SVG_DIR = Path(__file__).with_name("svgs")
_EMBED = {}


def embed(name: str) -> str:
    """Data URI de una pieza Fritzing (CC BY-SA 3.0), cacheada."""
    if name not in _EMBED:
        raw = (SVG_DIR / name).read_bytes()
        _EMBED[name] = "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii")
    return _EMBED[name]


# ---------------------------------------------------------------------------
# Configuracion general y geometria
# ---------------------------------------------------------------------------
PITCH = 22                    # paso entre columnas de la protoboard (px)
COLS = 63                     # columnas por protoboard (full-size)
BW = COLS * PITCH             # ancho de una protoboard (1386 px)
BH = 340                      # alto de una protoboard
B1X = 190                     # origen X protoboard 1 (deja margen para la fuente)
B2X = B1X + BW + 70           # origen X protoboard 2 (1646)
ESP_X = B2X + BW + 120        # origen X del ESP32 (3152)
ESP_W = 390
BY = 390                      # origen Y comun de las protoboards
ESP_Y = BY - 40               # ESP32 alineado a la derecha

W = ESP_X + ESP_W + 40        # ancho total (3582)
H = 1440                      # alto total

# Paleta por familia y matices por senal para distinguir cables paralelos
COLOR = {
    "power": "#d62828",
    "gnd":   "#4a5a70",
    "bcd":   "#178a4b",
    "inv":   "#7c3aed",
    "xor":   "#d97706",
    "and":   "#0284c7",
    "tmp":   "#64748b",
    "seg":   "#c2187a",
    "neutral": "#4a4a4a",
}

NET_COLOR = {
    "+5V": COLOR["power"],
    "GND": COLOR["gnd"],
    # BCD
    "D": "#15803d",
    "C": "#16a34a",
    "B": "#0d9488",
    "A": "#65a30d",
    # Negaciones
    "~C": "#7c3aed",
    "~B": "#9333ea",
    "~A": "#6d28d9",
    # XOR / XNOR
    "X1r": "#f59e0b",
    "X2r": "#ea580c",
    "X1":  "#d97706",
    "X2":  "#b45309",
    "X3":  "#c2410c",
    # Productos AND
    "P1": "#0284c7",
    "P2": "#0891b2",
    "P3": "#0369a1",
    "P4": "#0e7490",
    "P5": "#0d9488",
    "P6": "#2563eb",
    "P7": "#0369a1",
    # Temporales OR
    "t1": "#64748b",
    "t2": "#475569",
    "t3": "#64748b",
    "t4": "#475569",
    "t5": "#64748b",
    "t6": "#475569",
    "t7": "#64748b",
    # Segmentos
    "SEG_A": "#be185d",
    "SEG_B": "#db2777",
    "SEG_C": "#e11d48",
    "SEG_D": "#9d174d",
    "SEG_E": "#c026d3",
    "SEG_F": "#a21caf",
    "SEG_G": "#f43f5e",
}


def color_of(net: str) -> str:
    return NET_COLOR.get(net, COLOR["neutral"])


def cx(board_x: float, col: float) -> float:
    """Centro X de la columna `col` (1..COLS)."""
    return board_x + (col - 1) * PITCH + PITCH / 2


# Filas Y de la protoboard (5 agujeros arriba: a..e, 5 abajo: f..j)
Y_RAIL_TOP = BY + 28
ROW_TOP = [BY + 70, BY + 90, BY + 110, BY + 130, BY + 150]   # a, b, c, d, e
Y_UPPER = ROW_TOP[4]                                         # fila e (pines sup DIP)
ROW_BOT = [BY + 210, BY + 230, BY + 250, BY + 270, BY + 290] # f, g, h, i, j
Y_LOWER = ROW_BOT[0]                                         # fila f (pines inf DIP)
Y_RAIL_BOT = BY + 312


# ---------------------------------------------------------------------------
# Utilidades SVG (stdlib)
# ---------------------------------------------------------------------------
class SVG:
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h
        self.layers = {"bg": [], "wires": [], "comps": [], "dots": [], "labels": []}
        # Para los diagramas de montaje paso a paso:
        #   paso = 0        -> elemento base (componentes, siempre a opacidad plena)
        #   paso = 1..N     -> elemento que se anade en ese paso
        #   paso_max = None -> mapa completo; si es un numero, atenua los pasos < paso_max
        self.paso = 0
        self.paso_max: int | None = None
        self.atenuacion = 0.30

    def _add(self, layer: str, s: str):
        if self.paso_max is not None:
            if self.paso and self.paso > self.paso_max:
                return                      # aun no toca: se oculta
            if self.paso and self.paso < self.paso_max:
                s = f'<g opacity="{self.atenuacion}">{s}</g>'   # ya cableado: atenuado
        self.layers[layer].append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0, op=1, layer="comps"):
        self._add(
            layer,
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>',
        )

    def circle(self, x, y, r, fill="none", stroke="none", sw=1, layer="dots"):
        self._add(
            layer,
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>',
        )

    def image(self, x, y, w, h, name, preserve="none", layer="comps"):
        href = embed(name)
        self._add(
            layer,
            f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'preserveAspectRatio="{preserve}" xlink:href="{href}" href="{href}"/>',
        )

    def line(self, x1, y1, x2, y2, stroke="black", sw=2, dash=None, op=1, layer="wires"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self._add(
            layer,
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d} opacity="{op}"/>',
        )

    def poly(self, pts, stroke="black", sw=2, fill="none", dash=None, op=1, layer="wires"):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self._add(
            layer,
            f'<polyline points="{p}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{d} opacity="{op}"/>',
        )

    def text(self, x, y, s, size=11, fill="#222", anchor="middle",
             weight="normal", rotate=None, family="Helvetica, Arial, sans-serif", layer="labels"):
        t = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
        esc = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self._add(
            layer,
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{t}>{esc}</text>',
        )

    def tag(self, x, y, s, color, size=8.0, w=None, layer="labels"):
        label = str(s)
        tw = w if w else max(18, size * 0.62 * len(label) + 8)
        th = size * 1.65
        self.rect(x - tw / 2, y - th / 2, tw, th,
                  fill="#ffffff", stroke=color, sw=0.9, rx=3, layer=layer)
        self.text(x, y + size * 0.34, label, size=size, fill=color, weight="bold", layer=layer)

    def jdot(self, x, y, color, r=4.0):
        """Punto de union (nodo) sobre un bus o derivacion."""
        self.circle(x, y, r + 1.0, fill="#ffffff", layer="dots")
        self.circle(x, y, r, fill=color, layer="dots")

    def pin_hole_dot(self, x, y, color):
        """Marca el agujero exacto de la protoboard donde entra un cable."""
        self.circle(x, y, 3.6, fill=color, stroke="#ffffff", sw=0.9, layer="dots")

    def strip_trace(self, x, y1, y2, color):
        """Muestra la continuidad interna de la tira vertical de 5 agujeros hasta el pin."""
        self.line(x, y1, x, y2, color, 2.6, op=0.35, layer="wires")
        self.line(x, y1, x, y2, color, 1.1, op=0.85, layer="wires")

    def save(self, path: Path):
        defs = (
            "<defs>\n"
            '  <linearGradient id="chipBody" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#414852"/><stop offset="0.45" stop-color="#23282f"/>'
            '<stop offset="1" stop-color="#12161b"/></linearGradient>\n'
            '  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#8e969f"/><stop offset="0.45" stop-color="#e2e7ec"/>'
            '<stop offset="1" stop-color="#8e969f"/></linearGradient>\n'
            '  <linearGradient id="pcb" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#274669"/><stop offset="1" stop-color="#15253a"/></linearGradient>\n'
            "</defs>\n"
        )
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
            + defs
            + '<rect width="100%" height="100%" fill="#fbfcfd"/>\n'
        )
        body = []
        for name in ("bg", "wires", "comps", "dots", "labels"):
            body.append(f'<g id="layer-{name}">')
            body.extend(self.layers[name])
            body.append("</g>")
        path.write_text(head + "\n".join(body) + "\n</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Registro de pines (fuente unica de coordenadas y verificacion)
# ---------------------------------------------------------------------------
PIN_POS = {}   # (comp, pin_key) -> (board_x, col, side)  side in {"top", "bot"}
PIN_NET = {}   # (comp, pin_key) -> net_name

CHIPS_SPEC = [
    # (board_x, start_col, ref, part, up_nets [14..8], lo_nets [1..7])
    (B1X, 9,  "U1", "74LS04 (NOT)",
     ["+5V", None, None, "X2r", "X2", "X1r", "X1"],
     ["C", "~C", "B", "~B", "A", "~A", "GND"]),
    (B1X, 19, "U8", "74LS86 (XOR)",
     ["+5V", None, None, None, "B", "C", "X3"],
     ["C", "A", "X1r", "B", "A", "X2r", "GND"]),
    (B1X, 29, "U2", "74LS08 (AND)",
     ["+5V", "~B", "C", "P4", "~A", "B", "P3"],
     ["~C", "~A", "P1", "~C", "B", "P2", "GND"]),
    (B1X, 39, "U3", "74LS08 (AND)",
     ["+5V", None, None, None, "~A", "C", "P7"],
     ["P4", "A", "P5", "~B", "~A", "P6", "GND"]),
    (B2X, 2,  "U4", "74LS32 (OR)",
     ["+5V", "~B", "C", "t2", "X2", "~C", "SEG_B"],
     ["D", "B", "t1", "t1", "X1", "SEG_A", "GND"]),
    (B2X, 12, "U5", "74LS32 (OR)",
     ["+5V", "P5", "P2", "t4", "SEG_E", "D", "t3"],
     ["t2", "A", "SEG_C", "P1", "P3", "SEG_E", "GND"]),
    (B2X, 22, "U6", "74LS32 (OR)",
     ["+5V", "t6", "t5", "SEG_F", "P7", "P4", "t6"],
     ["t3", "t4", "SEG_D", "D", "P6", "t5", "GND"]),
    (B2X, 32, "U7", "74LS32 (OR)",
     ["+5V", None, None, None, None, None, None],
     ["D", "X3", "t7", "t7", "P3", "SEG_G", "GND"]),
]

DISP_COL = 51
DIP_COL = 2
DIV_START_COL = 42  # 7 divisores en columnas 42, 45, 48, 51, 54, 57, 60

SEG_ORDER = ["SEG_A", "SEG_B", "SEG_C", "SEG_D", "SEG_E", "SEG_F", "SEG_G"]
ESP32_GPIOS = [
    ("36 (VP)", "SEG_A"),
    ("39 (VN)", "SEG_B"),
    ("34",      "SEG_C"),
    ("35",      "SEG_D"),
    ("32",      "SEG_E"),
    ("33",      "SEG_F"),
    ("25",      "SEG_G"),
]

# ---------------------------------------------------------------------------
# Pasos de montaje (diagramas progresivos)
# ---------------------------------------------------------------------------
# (numero, titulo, lista de tareas). La guia de armado (project/assembling-guide.md)
# y el generador project/generar_pasos.py usan esta lista.
PASOS_MONTAJE = [
    (1, "Colocar los componentes",
     ["8 integrados DIP-14 (muesca a la izquierda, pin 1 abajo-izquierda)",
      "DIP switch de 4 posiciones",
      "Display de 7 segmentos (catodo comun)",
      "8 condensadores 104 de desacoplo",
      "Resistencias 330 Ω (x7), 10 kΩ (x4), 1 kΩ (x7) y 2.2 kΩ (x7)",
      "Fuente de 5 V y ESP32 DevKit (esta fuera de la protoboard)"]),
    (2, "Alimentacion: +5 V y GND de los chips",
     ["Puentes entre los rieles de las dos protoboards",
      "Fuente de 5 V a los rieles rojo (+5 V) y azul (GND)",
      "p14 de cada chip a +5 V y p7 a GND",
      "Condensador 104 entre p14 y p7 de cada chip"]),
    (3, "Entradas BCD desde el DIP switch",
     ["Pines 1-4 del DIP a +5 V",
      "Pines 5-8 del DIP a las resistencias de 10 kΩ y de ahi a GND",
      "Buses D, C, B y A hasta los pines de los chips"]),
    (4, "Logica intermedia: NOT, XOR y AND",
     ["Puentes U8 p3 -> U1 p9 (X1r) y U8 p6 -> U1 p11 (X2r)",
      "Negaciones ~C, ~B y ~A desde U1",
      "XOR/XNOR X1, X2 y X3",
      "Productos P1 a P7 (U2 y U3)"]),
    (5, "Etapa OR (U4 a U7)",
     ["Puentes internos t1, t6 y t7",
      "Puentes t5 (U6) y SEG_E (U5)",
      "Puentes entre chips t2, t3 y t4"]),
    (6, "Display de 7 segmentos",
     ["Bus de segmentos desde U4 a U7",
      "Resistencia de 330 Ω en serie con cada segmento",
      "Conexion a los pines del display (10,9,8,7,6 arriba; 1,2,3,4,5 abajo)",
      "Pines 3 y 8 del display a GND"]),
    (7, "Divisores de voltaje y ESP32",
     ["Divisores 1 kΩ / 2.2 kΩ de cada segmento",
      "Salida de 3.3 V a los GPIOs 36, 39, 34, 35, 32, 33 y 25",
      "GND del riel azul a un GND del ESP32 (tierra comun)"]),
]


def register_all_pins():
    # DIP switch
    for i, net in enumerate(("D", "C", "B", "A")):
        PIN_POS[("DIP", f"top{i+1}")] = (B1X, DIP_COL + i, "top")
        PIN_NET[("DIP", f"top{i+1}")] = "+5V"
        PIN_POS[("DIP", net)] = (B1X, DIP_COL + i, "bot")
        PIN_NET[("DIP", net)] = net

    # 8 chips DIP-14
    for bx, scol, ref, _part, up_nets, lo_nets in CHIPS_SPEC:
        for i, net in enumerate(up_nets):
            pnum = 14 - i
            PIN_POS[(ref, pnum)] = (bx, scol + i, "top")
            PIN_NET[(ref, pnum)] = net
        for i, net in enumerate(lo_nets):
            pnum = i + 1
            PIN_POS[(ref, pnum)] = (bx, scol + i, "bot")
            PIN_NET[(ref, pnum)] = net

    # Display 7 segmentos (10 pines)
    disp_top = [(10, "SEG_G"), (9, "SEG_F"), (8, "GND"), (7, "SEG_A"), (6, "SEG_B")]
    disp_bot = [(1, "SEG_E"), (2, "SEG_D"), (3, "GND"), (4, "SEG_C"), (5, None)]
    for i, (pnum, net) in enumerate(disp_top):
        PIN_POS[("DISP", pnum)] = (B1X, DISP_COL + i, "top")
        PIN_NET[("DISP", pnum)] = net
    for i, (pnum, net) in enumerate(disp_bot):
        PIN_POS[("DISP", pnum)] = (B1X, DISP_COL + i, "bot")
        PIN_NET[("DISP", pnum)] = net


def pin_xy(comp: str, pin, row_idx: int = 0) -> tuple[float, float]:
    """Devuelve (x, y) en la fila de agujeros elegida (0 = mas exterior al chip)."""
    bx, col, side = PIN_POS[(comp, pin)]
    x = cx(bx, col)
    # Para top: row_idx=0 es fila a (mas arriba), 4 es fila e (pin chip).
    # Para bot: row_idx=0 es fila j (mas abajo), 4 es fila f (pin chip).
    y = ROW_TOP[row_idx] if side == "top" else ROW_BOT[4 - row_idx]
    return x, y


# ---------------------------------------------------------------------------
# Dibujo de protoboards y componentes
# ---------------------------------------------------------------------------
def draw_breadboard(s: SVG, x0: float, name: str, subtitle: str):
    s.rect(x0, BY, BW, BH, fill="#f8f9fa", stroke="#b9c2cc", sw=2, rx=8, layer="bg")
    # Rieles de alimentacion
    s.line(x0 + 14, Y_RAIL_TOP, x0 + BW - 14, Y_RAIL_TOP, COLOR["power"], 4, layer="bg")
    s.line(x0 + 14, Y_RAIL_BOT, x0 + BW - 14, Y_RAIL_BOT, "#2b5fd9", 4, layer="bg")
    for c in range(1, COLS + 1):
        x = cx(x0, c)
        if c % 5 == 1:
            s.line(x - 4, Y_RAIL_TOP - 7, x - 4, Y_RAIL_TOP + 7, COLOR["power"], 1.4, layer="bg")
            s.line(x - 4, Y_RAIL_BOT - 7, x - 4, Y_RAIL_BOT + 7, "#2b5fd9", 1.4, layer="bg")
        # Pistas internas sutiles de las columnas de 5 agujeros (muestra continuidad vertical)
        s.line(x, ROW_TOP[0], x, ROW_TOP[4], "#e5e9ef", 3.2, layer="bg")
        s.line(x, ROW_BOT[0], x, ROW_BOT[4], "#e5e9ef", 3.2, layer="bg")
        for y in ROW_TOP + ROW_BOT:
            s.circle(x, y, 2.7, fill="#dfe3e8", stroke="#c3c9d0", sw=0.5, layer="bg")
        if c % 5 == 0 or c == 1:
            s.text(x, BY + 331, str(c), 8, "#7a828c", layer="bg")
    # Canal central
    s.rect(x0 + 8, BY + 170, BW - 16, 20, fill="#eceff3", stroke="#d7dce2", sw=0.6, layer="bg")
    s.text(x0 + 12, Y_RAIL_TOP - 9, "+5V", 9, COLOR["power"], anchor="start", weight="bold", layer="bg")
    s.text(x0 + BW - 12, Y_RAIL_TOP - 9, "+5V", 9, COLOR["power"], anchor="end", weight="bold", layer="bg")
    s.text(x0 + 12, Y_RAIL_BOT + 19, "GND", 9, "#2b5fd9", anchor="start", weight="bold", layer="bg")
    s.text(x0 + BW - 12, Y_RAIL_BOT + 19, "GND", 9, "#2b5fd9", anchor="end", weight="bold", layer="bg")


def draw_rail_bridge(s: SVG, x1: float, x2: float, y: float, color: str, label: str):
    s.line(x1, y, x2, y, color, 4.5, layer="wires")
    s.text((x1 + x2) / 2, y - 9, label, 8.5, color, weight="bold", layer="labels")


RES_BANDS = {
    "330":   ("#e67e22", "#e67e22", "#92400e", "#cbd5e1"),
    "10 k":  ("#92400e", "#111827", "#f59e0b", "#cbd5e1"),
    "1 k":   ("#92400e", "#111827", "#e67e22", "#cbd5e1"),
    "2.2 k": ("#dc2626", "#dc2626", "#dc2626", "#cbd5e1"),
}


def draw_resistor(s: SVG, x: float, y: float, vertical=False, value="330", size=28, label_side="right"):
    bands = RES_BANDS.get(value.replace(" Ω", "").strip(), RES_BANDS["330"])
    if vertical:
        s.line(x, y - size / 2 - 8, x, y - size / 2, "#9aa3ad", 1.5, layer="comps")
        s.line(x, y + size / 2, x, y + size / 2 + 8, "#9aa3ad", 1.5, layer="comps")
        s.rect(x - 5.5, y - size / 2, 11, size, fill="#e8d9b5", stroke="#9c8a63", sw=0.9, rx=4, layer="comps")
        for k, b in enumerate(bands):
            yy = y - size / 2 + 5 + k * (size - 10) / 3.5
            s.line(x - 5.5, yy, x + 5.5, yy, b, 2.5, layer="comps")
        if value:
            dx = 9 if label_side == "right" else -9
            anchor = "start" if label_side == "right" else "end"
            s.text(x + dx, y + 3, value, 7.5, "#334155", anchor=anchor, weight="bold", layer="labels")
    else:
        s.line(x - size / 2 - 8, y, x - size / 2, y, "#9aa3ad", 1.5, layer="comps")
        s.line(x + size / 2, y, x + size / 2 + 8, y, "#9aa3ad", 1.5, layer="comps")
        s.rect(x - size / 2, y - 5.5, size, 11, fill="#e8d9b5", stroke="#9c8a63", sw=0.9, rx=4, layer="comps")
        for k, b in enumerate(bands):
            xx = x - size / 2 + 5 + k * (size - 10) / 3.5
            s.line(xx, y - 5.5, xx, y + 5.5, b, 2.5, layer="comps")
        if value:
            s.text(x, y - 9, value, 7.5, "#334155", weight="bold", layer="labels")


def draw_capacitor(s: SVG, x: float, y: float, escala: float = 1.0, patas: float = 19.0):
    """Condensador ceramico 104 (0.1 uF) dibujado como vector propio.

    (x, y) es el centro del cuerpo. Se usa la misma geometria en el mapa y en
    la ficha de componentes, solo cambia la escala.
    """
    w, h = 16.0 * escala, 22.0 * escala
    s.line(x, y - h / 2 - patas, x, y - h / 2, "#8c8c8c", 2.6 * escala, layer="comps")
    s.line(x, y + h / 2, x, y + h / 2 + patas, "#8c8c8c", 2.6 * escala, layer="comps")
    s.rect(x - w / 2, y - h / 2, w, h, fill="#165696", stroke="#0b3a66",
           sw=1.2 * escala, rx=5.0 * escala, layer="comps")
    s.rect(x - 2.75 * escala, y - 4.25 * escala, 4.0 * escala, 17.0 * escala,
           fill="#3b82c4", stroke="none", rx=2.0 * escala, op=0.55, layer="comps")
    s.text(x, y + 2.0 * escala, "104", 6.4 * escala, "#ffffff", weight="bold", layer="labels")


def draw_source_body(s: SVG):
    """Paso 1: cuerpo de la fuente de 5 V (sin cables)."""
    src_x, src_y = 20, BY + 40
    s.image(src_x, src_y, 115, 225, "fuente.svg", layer="comps")
    s.text(src_x + 57, src_y - 10, "FUENTE 5 V DC", 10, "#1e293b", weight="bold", layer="labels")


def draw_resistors(s: SVG):
    """Paso 1: cuerpos de las resistencias (sin cables)."""
    seg_bus_y0 = BY + BH + 145
    res_bank_x = (B1X + BW + B2X) / 2
    for i, _net in enumerate(SEG_ORDER):
        by = seg_bus_y0 + i * 28
        draw_resistor(s, res_bank_x, by, vertical=False, value="330 Ω", size=28)
        div_col = DIV_START_COL + i * 3
        dcol_x = cx(B2X, div_col)
        gcol_x = cx(B2X, div_col + 1)
        draw_resistor(s, dcol_x, BY + 180, vertical=True,
                      value="1 k" if i == 0 else "", size=26, label_side="left")
        draw_resistor(s, gcol_x, BY + 180, vertical=True,
                      value="2.2 k" if i == 0 else "", size=26, label_side="right")
    # Pull-downs de 10 kΩ del DIP switch
    for i in range(4):
        px = cx(B1X, DIP_COL + i)
        draw_resistor(s, px, ROW_BOT[2], vertical=True, value=("10k" if i == 3 else ""), size=24)


def draw_dip_switch(s: SVG, board_x: float, col: int):
    """Paso 1: cuerpo del DIP switch (sin cables)."""
    x = cx(board_x, col) - 9
    w = 4 * PITCH - 4
    y, h = BY + 132, 76
    s.rect(x + 2, y + 3, w, h, fill="#000000", op=0.12, rx=4, layer="comps")
    s.rect(x, y, w, h, fill="url(#chipBody)", stroke="#0d0f13", sw=1.5, rx=4, layer="comps")
    s.text(x + w / 2, y + 12, "DIP SW 4", 9, "#eef2f7", weight="bold", layer="comps")
    for i, name in enumerate(("D", "C", "B", "A")):
        px = cx(board_x, col + i)
        s.rect(px - 4, Y_UPPER - 7, 8, 14, fill="url(#metal)", stroke="#7b848e", sw=0.5, rx=1, layer="comps")
        s.text(px, Y_UPPER - 13, str(i + 1), 7.5, COLOR["power"], weight="bold", layer="labels")
        s.rect(px - 7.5, BY + 154, 15, 24, fill="#e6e9ee", stroke="#7b848f", sw=0.8, rx=2, layer="comps")
        s.rect(px - 5.5, BY + 157 + (8 if i % 2 else 0), 11, 7,
               fill="#4d5663", stroke="#2c333c", sw=0.6, rx=1.5, layer="comps")
        s.text(px, BY + 151, "ON", 5.5, "#94a3b8", layer="comps")
        s.rect(px - 4, Y_LOWER - 7, 8, 14, fill="url(#metal)", stroke="#7b848e", sw=0.5, rx=1, layer="comps")
        s.tag(px, BY + 36, name, color_of(name), size=8, w=17)


def draw_dip_switch_wires(s: SVG, board_x: float, col: int):
    """Paso 3: DIP switch -> +5 V (pines 1-4) y pull-down 10 k a GND (pines 5-8)."""
    for i, name in enumerate(("D", "C", "B", "A")):
        px = cx(board_x, col + i)
        # Pin superior -> +5V
        s.line(px, Y_UPPER - 7, px, Y_RAIL_TOP, COLOR["power"], 1.8, layer="wires")
        s.jdot(px, Y_RAIL_TOP, COLOR["power"], 3.0)
        # Pin inferior + pull-down 10 kOhm a GND
        s.strip_trace(px, Y_LOWER, ROW_BOT[4], color_of(name))
        s.line(px, Y_LOWER + 7, px, Y_RAIL_BOT, COLOR["gnd"], 1.4, layer="wires")
        s.jdot(px, Y_RAIL_BOT, COLOR["gnd"], 3.0)


def draw_chip(s: SVG, board_x: float, col: int, ref: str, part: str, up_nets, lo_nets):
    """DIP-14 cruzando el canal central (muesca izquierda, pin 1 abajo-izq)."""
    x = cx(board_x, col) - PITCH / 2 + 3
    w = 7 * PITCH - 6
    s.image(x, Y_UPPER - 4, w, 68, part.split()[0] + ".svg", layer="comps")
    title = f"{ref} · {part}"
    tw = max(72, len(title) * 5.2 + 12)
    s.rect(x + w / 2 - tw / 2, BY + 42, tw, 15, fill="#f8f9fa", stroke="none", rx=3, layer="labels")
    s.text(x + w / 2, BY + 53, title, 8.8, "#1e293b", weight="bold", layer="labels")

    nums_up = [14, 13, 12, 11, 10, 9, 8]
    nums_lo = list(range(1, 8))

    # Numeracion y etiquetas de pines (sin cruzar la zona de cables)
    for i, net in enumerate(up_nets):
        px = cx(board_x, col + i)
        s.text(px, Y_UPPER - 9, str(nums_up[i]), 7.2, "#334155", weight="bold", layer="labels")
        if net and net not in ("+5V", "libre"):
            ty = BY - 16 if i % 2 == 0 else BY - 32
            s.tag(px, ty, net, color_of(net), size=7.2)

    for i, net in enumerate(lo_nets):
        px = cx(board_x, col + i)
        s.text(px, Y_LOWER + 15, str(nums_lo[i]), 7.2, "#334155", weight="bold", layer="labels")
        if net and net not in ("GND", "libre"):
            ty = BY + BH + 16 if i % 2 == 0 else BY + BH + 32
            s.tag(px, ty, net, color_of(net), size=7.2)


def draw_power(s: SVG):
    """Paso 2: puentes de rieles, fuente de 5 V y alimentacion p14/p7 de los chips."""
    # Puentes entre los rieles de las dos protoboards
    draw_rail_bridge(s, B1X + BW, B2X, Y_RAIL_TOP, COLOR["power"], "+5V")
    draw_rail_bridge(s, B1X + BW, B2X, Y_RAIL_BOT, COLOR["gnd"], "GND")

    # Fuente 5 V: cables hacia los rieles (el cuerpo se dibuja en el paso 1)
    src_x, src_y = 20, BY + 40
    s.poly([(src_x + 90, src_y + 185), (B1X - 18, src_y + 185),
            (B1X - 18, Y_RAIL_TOP), (B1X + 14, Y_RAIL_TOP)],
           stroke=COLOR["power"], sw=3.0, layer="wires")
    s.tag(B1X - 24, Y_RAIL_TOP + 22, "+5V", COLOR["power"], size=8)
    s.poly([(src_x + 55, src_y + 215), (B1X - 28, src_y + 215),
            (B1X - 28, Y_RAIL_BOT), (B1X + 14, Y_RAIL_BOT)],
           stroke=COLOR["gnd"], sw=3.0, layer="wires")
    s.tag(B1X - 26, Y_RAIL_BOT - 20, "GND", COLOR["gnd"], size=8)

    # p14/p7 de cada chip + condensador de desacoplo 104
    for bx, scol, ref, _part, _up, _lo in CHIPS_SPEC:
        p14x = cx(bx, scol)
        p7x = cx(bx, scol + 6)
        s.line(p14x, Y_UPPER - 4, p14x, Y_RAIL_TOP, COLOR["power"], 2.0, layer="wires")
        s.jdot(p14x, Y_RAIL_TOP, COLOR["power"], 3.4)
        s.line(p7x, Y_LOWER + 4, p7x, Y_RAIL_BOT, COLOR["gnd"], 2.0, layer="wires")
        s.jdot(p7x, Y_RAIL_BOT, COLOR["gnd"], 3.4)

        cap_x = cx(bx, scol + 7)
        cap_top_y = Y_UPPER   # fila e (patita superior del cap)
        cap_bot_y = Y_LOWER   # fila f (patita inferior del cap)
        s.line(cap_x, Y_RAIL_TOP, cap_x, ROW_TOP[0], COLOR["power"], 2.2, layer="wires")
        s.strip_trace(cap_x, ROW_TOP[0], cap_top_y, COLOR["power"])
        s.pin_hole_dot(cap_x, cap_top_y, COLOR["power"])
        s.jdot(cap_x, Y_RAIL_TOP, COLOR["power"], 3.2)

        s.line(cap_x, ROW_BOT[4], cap_x, Y_RAIL_BOT, COLOR["gnd"], 2.2, layer="wires")
        s.strip_trace(cap_x, cap_bot_y, ROW_BOT[4], COLOR["gnd"])
        s.pin_hole_dot(cap_x, cap_bot_y, COLOR["gnd"])
        s.jdot(cap_x, Y_RAIL_BOT, COLOR["gnd"], 3.2)

        # Enlace visual explicito hacia p7 (adyacente en col+6): aclara el par p14-p7
        s.line(p7x, ROW_BOT[3], cap_x, ROW_BOT[3], COLOR["gnd"], 1.4, dash="2,2", layer="wires")
        s.jdot(p7x, ROW_BOT[3], COLOR["gnd"], 2.6)
        s.jdot(cap_x, ROW_BOT[3], COLOR["gnd"], 2.6)

        cap_num = ref.replace("U", "C")
        draw_capacitor(s, cap_x, BY + 180)
        # Referencia C1..C8 en el hueco libre entre el cable de p7 y la pata del
        # condensador (no se superpone a ningun cable).
        s.text(cap_x - 11, BY + 240, cap_num, 6.8, "#334155", weight="bold", layer="labels")


def draw_display(s: SVG, board_x: float, col: int):
    """Display 7 segmentos de 10 pines (catodo comun)."""
    s.image(cx(board_x, col + 2) - 24, Y_UPPER - 5, 48, 70, "display_7seg.svg", layer="comps")
    mid_x = cx(board_x, col + 2)
    s.text(mid_x, BY + 52, "DISPLAY 7-SEG (CC)", 8.8, "#1e293b", weight="bold", layer="labels")
    s.text(mid_x, BY + 258, "p5 (DP) libre", 7.2, "#64748b", layer="labels")

    top = [("10", "g", "SEG_G"), ("9", "f", "SEG_F"), ("8", "GND", "GND"),
           ("7", "a", "SEG_A"), ("6", "b", "SEG_B")]
    bot = [("1", "e", "SEG_E"), ("2", "d", "SEG_D"), ("3", "GND", "GND"),
           ("4", "c", "SEG_C"), ("5", "DP", None)]

    # Patitas del display: unen visualmente el cuerpo con cada agujero de pin
    # para que las conexiones no queden "volando".
    cuerpo_izq, cuerpo_der = mid_x - 24, mid_x + 24
    cuerpo_sup, cuerpo_inf = Y_UPPER - 5, Y_UPPER - 5 + 70
    for i, (_num, _seg, _net) in enumerate(top):
        px = cx(board_x, col + i)
        if px < cuerpo_izq:
            s.line(px, Y_UPPER, cuerpo_izq, Y_UPPER, "#9aa3ad", 2.0, layer="comps")
        elif px > cuerpo_der:
            s.line(cuerpo_der, Y_UPPER, px, Y_UPPER, "#9aa3ad", 2.0, layer="comps")
        else:
            s.line(px, Y_UPPER, px, cuerpo_sup, "#9aa3ad", 2.0, layer="comps")
    for i, (_num, _seg, _net) in enumerate(bot):
        px = cx(board_x, col + i)
        if px < cuerpo_izq:
            s.line(px, Y_LOWER, cuerpo_izq, Y_LOWER, "#9aa3ad", 2.0, layer="comps")
        elif px > cuerpo_der:
            s.line(cuerpo_der, Y_LOWER, px, Y_LOWER, "#9aa3ad", 2.0, layer="comps")
        else:
            s.line(px, Y_LOWER, px, cuerpo_inf, "#9aa3ad", 2.0, layer="comps")
    for i, (num, seg_ch, net) in enumerate(top):
        px = cx(board_x, col + i)
        s.text(px, Y_UPPER - 10, num, 7.2, "#334155", weight="bold", layer="labels")
        if net:
            lbl = f"{seg_ch}" if net != "GND" else "GND"
            s.tag(px, BY - 16 if i % 2 == 0 else BY - 32, lbl, color_of(net), size=7.5)
    for i, (num, seg_ch, net) in enumerate(bot):
        px = cx(board_x, col + i)
        s.text(px, Y_LOWER + 16, num, 7.2, "#334155", weight="bold", layer="labels")
        if net:
            lbl = f"{seg_ch}" if net != "GND" else "GND"
            s.tag(px, BY + BH + 16 if i % 2 == 0 else BY + BH + 32, lbl, color_of(net), size=7.5)


def draw_esp32(s: SVG, x: float, y: float):
    w, h = ESP_W, 590
    s.rect(x, y, w, h, fill="#20354f", stroke="#0d1b2a", sw=2, rx=12, layer="comps")
    s.text(x + w / 2, y + 30, "ESP32 DevKit", 17, "#ffffff", weight="bold", layer="labels")
    # USB
    s.rect(x + w / 2 - 34, y - 16, 68, 34, fill="#a9b2bd", stroke="#6d7681", sw=1.5, rx=3, layer="comps")
    s.rect(x + w / 2 - 22, y - 8, 44, 18, fill="#5c6672", layer="comps")
    # Modulo RF
    s.rect(x + 55, y + 66, w - 110, 126, fill="#111820", stroke="#39495c", sw=1.5, rx=4, layer="comps")
    s.poly([(x + w - 108, y + 74), (x + w - 62, y + 74), (x + w - 62, y + 120),
            (x + w - 72, y + 120), (x + w - 72, y + 92), (x + w - 82, y + 92),
            (x + w - 82, y + 112), (x + w - 92, y + 112), (x + w - 92, y + 84),
            (x + w - 108, y + 84)], fill="none", stroke="#c9a24a", sw=2, layer="comps")
    s.rect(x + 66, y + 78, 180, 102, fill="url(#metal)", stroke="#737c86", sw=1, rx=3, layer="comps")
    s.text(x + 156, y + 134, "ESP32-WROOM", 13, "#1a222b", weight="bold", layer="labels")
    # Pines derechos decorativos
    for i in range(14):
        hy = y + 240 + i * 21
        s.circle(x + w - 28, hy, 5, fill="#d9dde3", stroke="#8b939d", sw=0.7, layer="comps")
        s.circle(x + w - 28, hy, 2, fill="#b0762a", layer="comps")
    # GPIOs de entrada (divisores 3.3 V)
    s.text(x + 36, y + 230, "ENTRADAS 3.3 V (desde divisores)", 9.5, "#9ec5ff", anchor="start", weight="bold", layer="labels")
    for i, (gpio, net) in enumerate(ESP32_GPIOS):
        gy = y + 258 + i * 36
        s.circle(x + 28, gy, 5.5, fill="#d9dde3", stroke="#8b939d", sw=0.8, layer="comps")
        s.text(x + 42, gy + 4, f"GPIO {gpio}", 10, "#ffffff", anchor="start", layer="labels")
        s.tag(x + 154, gy, net, color_of(net), size=8, w=58)
    # Aviso y GND comun
    s.text(x + w / 2, y + 522, "Opcional DIP: 26=D · 27=C · 14=B · 13=A", 9, "#9ec5ff", layer="labels")
    s.text(x + w / 2, y + 542, "NO conectar +5 V a 3V3 ni VIN con USB", 9, "#fca5a5", weight="bold", layer="labels")
    gnd_y = y + h - 20
    s.circle(x + 28, gnd_y, 5.5, fill="#d9dde3", stroke="#8b939d", sw=0.8, layer="comps")
    s.text(x + 42, gnd_y + 4, "GND (tierra comun obligatoria)", 9.5, "#9ec5ff", anchor="start", weight="bold", layer="labels")


# ---------------------------------------------------------------------------
# Cableado completo y verificado por netlist
# ---------------------------------------------------------------------------
def wire_path(s: SVG, pts, net: str, sw=2.0, label=False, label_idx=0, label_dy=-9):
    c = color_of(net)
    s.poly(pts, stroke=c, sw=sw, layer="wires")
    if label:
        i = min(label_idx, len(pts) - 2)
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        s.tag((x1 + x2) / 2, (y1 + y2) / 2 + label_dy, net, c, size=7.8)


def draw_bus_tap_to_pin(s: SVG, bus_y: float, comp: str, pin, net: str,
                        alley_col=None, alley_board=None, row_idx=1, x_shift=0.0):
    """Conecta una linea de bus horizontal (arriba o abajo) con un pin exacto."""
    c = color_of(net)
    bx, col, side = PIN_POS[(comp, pin)]
    px, py = pin_xy(comp, pin, row_idx=row_idx)
    pin_edge_y = Y_UPPER if side == "top" else Y_LOWER
    is_top_bus = bus_y < BY

    # Traza vertical interna de la tira hasta el pin del componente
    s.strip_trace(px, py, pin_edge_y, c)

    if (is_top_bus and side == "top") or (not is_top_bus and side == "bot"):
        # Mismo lado: bajada/subida vertical directa al agujero del pin
        s.line(px, bus_y, px, py, c, 1.9, layer="wires")
        s.jdot(px, bus_y, c, 3.6)
        s.pin_hole_dot(px, py, c)
        return px
    else:
        # Lado opuesto: cruza por el callejon libre especificado entre chips
        ax = cx(alley_board or bx, alley_col) + x_shift
        s.poly([(ax, bus_y), (ax, py), (px, py)], stroke=c, sw=1.9, layer="wires")
        s.jdot(ax, bus_y, c, 3.6)
        s.pin_hole_dot(px, py, c)
        return ax


def draw_wires(s: SVG):
    # ---- Paso 2: alimentacion (+5 V y GND de los chips) ------------------
    s.paso = 2
    draw_power(s)

    # ---- Paso 3: entradas BCD -------------------------------------------
    s.paso = 3
    draw_dip_switch_wires(s, B1X, DIP_COL)

    # 3. BUS BCD (D, C, B, A) debajo de las protoboards (y = 785..830)
    bcd_y = {"D": BY + BH + 55, "C": BY + BH + 72, "B": BY + BH + 89, "A": BY + BH + 106}
    bcd_targets = {
        "D": [
            ("U4", 1, None, None, 1, 0),
            ("U5", 9, 20, B2X, 0, -5),
            ("U6", 4, None, None, 1, 0),
            ("U7", 1, None, None, 1, 0),
        ],
        "C": [
            ("U1", 1, None, None, 1, 0),
            ("U8", 1, None, None, 1, 0),
            ("U8", 9, 27, B1X, 1, -4),
            ("U2", 12, 37, B1X, 0, -6),
            ("U3", 9, 47, B1X, 0, -5),
            ("U4", 12, 1, B2X, 1, -4),
        ],
        "B": [
            ("U1", 3, None, None, 1, 0),
            ("U8", 4, None, None, 1, 0),
            ("U8", 10, 27, B1X, 0, 4),
            ("U2", 5, None, None, 1, 0),
            ("U2", 9, 37, B1X, 1, 1),
            ("U4", 2, None, None, 1, 0),
        ],
        "A": [
            ("U1", 5, None, None, 1, 0),
            ("U8", 2, None, None, 1, 0),
            ("U8", 5, None, None, 2, 0),
            ("U3", 2, None, None, 1, 0),
            ("U5", 2, None, None, 1, 0),
        ],
    }
    for net in ("D", "C", "B", "A"):
        by = bcd_y[net]
        sx, sy = pin_xy("DIP", net, row_idx=0)
        xs = [sx]
        for comp, pin, acol, abx, ridx, xsh in bcd_targets[net]:
            tx = draw_bus_tap_to_pin(s, by, comp, pin, net, acol, abx, ridx, xsh)
            xs.append(tx)
        # Baja del DIP switch al bus y traza exactamente hasta el ultimo consumidor
        s.line(sx, sy, sx, by, color_of(net), 2.0, layer="wires")
        s.pin_hole_dot(sx, sy, color_of(net))
        s.jdot(sx, by, color_of(net), 3.6)
        s.line(min(xs), by, max(xs), by, color_of(net), 2.1, layer="wires")
        s.tag(cx(B1X, 7), by, f"Bus {net}", color_of(net), size=7.8, w=42)

    # ---- Paso 4: logica intermedia (NOT, XOR, AND) ----------------------
    s.paso = 4
    # 4. Conexiones directas U8 -> U1 (X1r = U8 p3 -> U1 p9 ; X2r = U8 p6 -> U1 p11)
    # Cruzan por el callejon libre cols 17..18 (sin tocar C1 en col 16)
    x1_src = pin_xy("U8", 3, row_idx=2)
    x1_dst = pin_xy("U1", 9, row_idx=2)
    ax1 = cx(B1X, 18) + 9
    s.strip_trace(x1_src[0], Y_LOWER, x1_src[1], color_of("X1r"))
    s.strip_trace(x1_dst[0], Y_UPPER, x1_dst[1], color_of("X1r"))
    s.poly([x1_src, (ax1, x1_src[1]), (ax1, x1_dst[1]), x1_dst],
           stroke=color_of("X1r"), sw=2.0, layer="wires")
    s.pin_hole_dot(*x1_src, color_of("X1r"))
    s.pin_hole_dot(*x1_dst, color_of("X1r"))

    x2_src = pin_xy("U8", 6, row_idx=1)
    x2_dst = pin_xy("U1", 11, row_idx=1)
    ax2 = cx(B1X, 18) + 3
    s.strip_trace(x2_src[0], Y_LOWER, x2_src[1], color_of("X2r"))
    s.strip_trace(x2_dst[0], Y_UPPER, x2_dst[1], color_of("X2r"))
    s.poly([x2_src, (ax2, x2_src[1]), (ax2, x2_dst[1]), x2_dst],
           stroke=color_of("X2r"), sw=2.0, layer="wires")
    s.pin_hole_dot(*x2_src, color_of("X2r"))
    s.pin_hole_dot(*x2_dst, color_of("X2r"))

    # 5. Canales superiores: Negaciones (~C, ~B, ~A), XOR/XNOR (X1, X2, X3) y Productos (P1..P7)
    top_specs = [
        # (net, y_track, (src_comp, src_pin, src_acol, src_abx, src_row, src_xsh),
        #  [(dst_comp, dst_pin, dst_acol, dst_abx, dst_row, dst_xsh), ...], label_x)
        ("~C", 136, ("U1", 2, 17, B1X, 2, -5), [
            ("U2", 1, 28, B1X, 2, -4),
            ("U2", 4, 28, B1X, 1, 3),
            ("U4", 9, None, None, 1, 0),
        ], cx(B1X, 21)),
        ("~B", 152, ("U1", 4, 17, B1X, 1, 3), [
            ("U2", 13, None, None, 1, 0),
            ("U3", 4, 38, B1X, 2, 7),
            ("U4", 13, None, None, 1, 0),
        ], cx(B1X, 23)),
        ("~A", 168, ("U1", 6, 18, B1X, 0, -4), [
            ("U2", 2, 28, B1X, 0, 9),
            ("U2", 10, None, None, 1, 0),
            ("U3", 5, 38, B1X, 0, 13),
            ("U3", 10, None, None, 1, 0),
        ], cx(B1X, 25)),
        ("X1", 190, ("U1", 8, None, None, 0, 0), [
            ("U4", 5, 1, B2X, 0, 4),
        ], cx(B1X, 53)),
        ("X2", 206, ("U1", 10, None, None, 0, 0), [
            ("U4", 10, None, None, 0, 0),
        ], cx(B1X, 55)),
        ("X3", 222, ("U8", 8, None, None, 0, 0), [
            ("U7", 2, 31, B2X, 0, -4),
        ], cx(B1X, 57)),
        ("P1", 244, ("U2", 3, 37, B1X, 1, 8), [
            ("U5", 4, 10, B2X, 1, 4),
        ], cx(B1X, 50)),
        ("P2", 260, ("U2", 6, 38, B1X, 0, -6), [
            ("U5", 12, None, None, 1, 0),
        ], cx(B1X, 52)),
        ("P3", 276, ("U2", 8, None, None, 0, 0), [
            ("U5", 5, 11, B2X, 0, -4),
            ("U7", 5, 31, B2X, 1, 4),
        ], cx(B1X, 54)),
        ("P4", 292, ("U2", 11, None, None, 1, 0), [
            ("U3", 1, 38, B1X, 2, 1),
            ("U6", 9, None, None, 1, 0),
        ], cx(B1X, 56)),
        ("P5", 308, ("U3", 3, 47, B1X, 1, 3), [
            ("U5", 13, None, None, 1, 0),
        ], cx(B1X, 58)),
        ("P6", 324, ("U3", 6, 48, B1X, 0, 0), [
            ("U6", 5, 21, B2X, 1, 5),
        ], cx(B1X, 60)),
        ("P7", 340, ("U3", 8, None, None, 0, 0), [
            ("U6", 10, None, None, 1, 0),
        ], cx(B1X, 62)),
    ]

    for net, y_trk, src, dsts, lx in top_specs:
        c = color_of(net)
        sx = draw_bus_tap_to_pin(s, y_trk, *src[:2], net, *src[2:])
        xs = [sx]
        for d in dsts:
            dx = draw_bus_tap_to_pin(s, y_trk, *d[:2], net, *d[2:])
            xs.append(dx)
        s.line(min(xs), y_trk, max(xs), y_trk, c, 2.0, layer="wires")
        s.tag(lx, y_trk, net, c, size=7.8)

    # ---- Paso 5: etapa OR (U4..U7) --------------------------------------
    s.paso = 5
    # 6. Puentes locales e intermedios de la etapa OR (U4..U7)
    # Internos en el mismo chip (U4 t1: p3->p4, U6 t6: p8->p13, U7 t7: p3->p4)
    for comp, p_out, p_in, net, ridx in (
        ("U4", 3, 4, "t1", 2),
        ("U7", 3, 4, "t7", 2),
        ("U6", 8, 13, "t6", 2),
    ):
        a = pin_xy(comp, p_out, row_idx=ridx)
        b = pin_xy(comp, p_in, row_idx=ridx)
        edge_y = Y_UPPER if PIN_POS[(comp, p_out)][2] == "top" else Y_LOWER
        s.strip_trace(a[0], edge_y, a[1], color_of(net))
        s.strip_trace(b[0], edge_y, b[1], color_of(net))
        s.line(a[0], a[1], b[0], b[1], color_of(net), 2.2, layer="wires")
        s.pin_hole_dot(*a, color_of(net))
        s.pin_hole_dot(*b, color_of(net))

    # U6 t5: p6 (abajo) -> p12 (arriba) por callejon 30 (sin tocar C6 en col 29)
    t5a = pin_xy("U6", 6, row_idx=1)
    t5b = pin_xy("U6", 12, row_idx=1)
    at5 = cx(B2X, 30) - 4
    s.strip_trace(t5a[0], Y_LOWER, t5a[1], color_of("t5"))
    s.strip_trace(t5b[0], Y_UPPER, t5b[1], color_of("t5"))
    s.poly([t5a, (at5, t5a[1]), (at5, t5b[1]), t5b], stroke=color_of("t5"), sw=2.0, layer="wires")
    s.pin_hole_dot(*t5a, color_of("t5"))
    s.pin_hole_dot(*t5b, color_of("t5"))

    # U5 SEG_E: p6 (abajo) -> p10 (arriba) por callejon 20 (sin tocar C5 en col 19)
    se_a = pin_xy("U5", 6, row_idx=1)
    se_b = pin_xy("U5", 10, row_idx=1)
    ase = cx(B2X, 20) + 2
    s.strip_trace(se_a[0], Y_LOWER, se_a[1], color_of("SEG_E"))
    s.strip_trace(se_b[0], Y_UPPER, se_b[1], color_of("SEG_E"))
    s.poly([se_a, (ase, se_a[1]), (ase, se_b[1]), se_b], stroke=color_of("SEG_E"), sw=2.0, layer="wires")
    s.pin_hole_dot(*se_a, color_of("SEG_E"))
    s.pin_hole_dot(*se_b, color_of("SEG_E"))

    # Inter-chips U4->U5 (t2) y U5->U6 (t3, t4) en pistas locales dedicadas sobre protoboard 2
    for net, y_loc, src, dst in (
        ("t2", 340, ("U4", 11, None, None, 1, 0), ("U5", 1, 10, B2X, 2, -4)),
        ("t3", 324, ("U5", 8, None, None, 1, 0),  ("U6", 1, 21, B2X, 1, -3)),
        ("t4", 340, ("U5", 11, None, None, 1, 0), ("U6", 2, 20, B2X, 0, 9)),
    ):
        sx = draw_bus_tap_to_pin(s, y_loc, *src[:2], net, *src[2:])
        dx = draw_bus_tap_to_pin(s, y_loc, *dst[:2], net, *dst[2:])
        s.line(sx, y_loc, dx, y_loc, color_of(net), 2.0, layer="wires")
        s.tag((sx + dx) / 2, y_loc, net, color_of(net), size=7.6)

    # 7. BUS DE SEGMENTOS (SEG_A..SEG_G) debajo del Bus BCD -> Display (330 Ohm) y Divisores
    seg_sources = {
        "SEG_A": ("U4", 6, None, None, 0, 0),
        "SEG_B": ("U4", 8, 11, B2X, 1, 4),
        "SEG_C": ("U5", 3, None, None, 0, 0),
        "SEG_D": ("U6", 3, None, None, 0, 0),
        "SEG_E": ("U5", 6, None, None, 0, 0),
        "SEG_F": ("U6", 11, 30, B2X, 0, 4),
        "SEG_G": ("U7", 6, None, None, 0, 0),
    }

    # Destinos en Display (4 pines arriba via callejones izq/der del display, 3 pines abajo directos)
    disp_routes = {
        "SEG_G": (10, 49, 1),   # pin 10 (col 51 top) via col 49
        "SEG_F": (9,  50, 0),   # pin 9  (col 52 top) via col 50
        "SEG_A": (7,  57, 0),   # pin 7  (col 54 top) via col 57
        "SEG_B": (6,  58, 1),   # pin 6  (col 55 top) via col 58
        "SEG_E": (1,  None, 0), # pin 1  (col 51 bot) directo
        "SEG_D": (2,  None, 0), # pin 2  (col 52 bot) directo
        "SEG_C": (4,  None, 0), # pin 4  (col 54 bot) directo
    }

    # ---- Paso 6: display de 7 segmentos ---------------------------------
    s.paso = 6
    # Display pines comunes a GND (pin 3 abajo directo, pin 8 arriba por col 56)
    p3x, p3y = pin_xy("DISP", 3, row_idx=0)
    s.strip_trace(p3x, Y_LOWER, p3y, COLOR["gnd"])
    s.line(p3x, p3y, p3x, Y_RAIL_BOT, COLOR["gnd"], 2.0, layer="wires")
    s.pin_hole_dot(p3x, p3y, COLOR["gnd"])
    s.jdot(p3x, Y_RAIL_BOT, COLOR["gnd"], 3.4)

    p8x, p8y = pin_xy("DISP", 8, row_idx=2)
    c56 = cx(B1X, 56)
    s.strip_trace(p8x, Y_UPPER, p8y, COLOR["gnd"])
    s.poly([(p8x, p8y), (c56, p8y), (c56, Y_RAIL_BOT)], stroke=COLOR["gnd"], sw=2.0, layer="wires")
    s.pin_hole_dot(p8x, p8y, COLOR["gnd"])
    s.jdot(c56, Y_RAIL_BOT, COLOR["gnd"], 3.4)

    # Divisores en protoboard 2 (cols 42, 45, 48, 51, 54, 57, 60)
    seg_bus_y0 = BY + BH + 145
    res_bank_x = (B1X + BW + B2X) / 2  # banco de R 330 Ohm centrado bajo el puente entre protoboards

    for i, net in enumerate(SEG_ORDER):
        c = color_of(net)
        by = seg_bus_y0 + i * 28

        # ---- Paso 6: derivacion al display (con R 330 en serie) ----------
        s.paso = 6
        # (a) Fuente desde U4..U7
        src = seg_sources[net]
        sx = draw_bus_tap_to_pin(s, by, *src[:2], net, *src[2:])

        # (b) Derivacion izquierda hacia el Display pasando EN SERIE por R 330 Ohm
        #     (lado derecho de R = res_bank_x + 22 conectado a sx; lado izquierdo = res_bank_x - 22 hacia Display)
        d_pin, d_acol, d_row = disp_routes[net]
        if d_acol is None:
            dx = cx(B1X, PIN_POS[("DISP", d_pin)][1])
            _, dy = pin_xy("DISP", d_pin, row_idx=d_row)
            s.strip_trace(dx, Y_LOWER, dy, c)
            s.poly([(res_bank_x - 22, by), (dx, by), (dx, dy)], stroke=c, sw=1.9, layer="wires")
            s.pin_hole_dot(dx, dy, c)
        else:
            dx = cx(B1X, d_acol)
            px, py = pin_xy("DISP", d_pin, row_idx=d_row)
            s.strip_trace(px, Y_UPPER, py, c)
            s.poly([(res_bank_x - 22, by), (dx, by), (dx, py), (px, py)], stroke=c, sw=1.9, layer="wires")
            s.pin_hole_dot(px, py, c)

        # Bus sin atenuar desde R 330 (lado derecho) -> U4..U7 -> entrada del divisor
        s.line(res_bank_x + 22, by, sx, by, c, 2.0, layer="wires")

        # ---- Paso 7: divisores de voltaje y ESP32 -------------------------
        s.paso = 7
        # (c) Derivacion derecha hacia el divisor 1 k / 2.2 k en protoboard 2
        div_col = DIV_START_COL + i * 3
        dcol_x = cx(B2X, div_col)
        gcol_x = cx(B2X, div_col + 1)

        # Bus SEG_X llega hasta la entrada del divisor (fila j de div_col) y sube por la tira hasta R 1 kOhm
        s.line(sx, by, dcol_x, by, c, 2.0, layer="wires")
        s.poly([(dcol_x, by), (dcol_x, ROW_BOT[4])], stroke=c, sw=1.9, layer="wires")
        s.strip_trace(dcol_x, ROW_BOT[0], ROW_BOT[4], c)
        s.pin_hole_dot(dcol_x, ROW_BOT[4], c)
        s.jdot(dcol_x, by, c, 3.6)

        # Etiqueta clara del bus de segmento (en zona despejada bajo el inicio de Protoboard 2)
        s.tag(B2X + 30, by, net, c, size=7.8, w=42)

        # R 1 kOhm cruzando el canal central en div_col (fila f -> fila e)
        if i == 0:
            dtitle = "DIVISORES 5V→3.3V (1 kΩ + 2.2 kΩ)"
            dtw = len(dtitle) * 5.1 + 12
            s.rect(dcol_x - 6, BY + 42, dtw, 15, fill="#f8f9fa", stroke="none", rx=3, layer="labels")
            s.text(dcol_x, BY + 53, dtitle, 8.8, "#1e293b", anchor="start", weight="bold", layer="labels")

        # Nodo 3.3 V en mitad superior de div_col (tira e..a conectada a jumper + salida ESP32)
        s.strip_trace(dcol_x, ROW_TOP[0], ROW_TOP[4], c)
        s.line(dcol_x, ROW_TOP[2], gcol_x, ROW_TOP[2], c, 1.8, layer="wires")
        s.jdot(dcol_x, ROW_TOP[2], c, 3.3)
        s.strip_trace(gcol_x, ROW_TOP[2], ROW_TOP[4], c)
        s.pin_hole_dot(gcol_x, ROW_TOP[2], c)
        s.strip_trace(gcol_x, ROW_BOT[0], ROW_BOT[1], COLOR["gnd"])
        s.line(gcol_x, ROW_BOT[1], gcol_x, Y_RAIL_BOT, COLOR["gnd"], 1.6, layer="wires")
        s.jdot(gcol_x, Y_RAIL_BOT, COLOR["gnd"], 3.0)

        # Salida 3.3 V desde fila a de div_col -> canal superior sin cruces -> GPIO del ESP32
        # (SEG_A sale mas alto y gira mas cerca del ESP32; SEG_G sale mas bajo y gira antes -> 0 cruces!)
        y_out = BY - 116 + i * 15
        x_drop = ESP_X - 24 - (6 - i) * 14
        gpio_y = ESP_Y + 258 + i * 36
        s.poly([(dcol_x, ROW_TOP[0]), (dcol_x, y_out), (x_drop, y_out),
                (x_drop, gpio_y), (ESP_X + 28, gpio_y)], stroke=c, sw=1.9, layer="wires")
        s.pin_hole_dot(dcol_x, ROW_TOP[0], c)
        s.tag(dcol_x, BY - 13, net.replace("SEG_", "N_"), c, size=6.6, w=20)

    # ---- Paso 7 (continuacion): tierra comun -----------------------------
    s.paso = 7
    # 8. Tierra comun obligatoria: riel GND protoboard 2 -> ESP32 GND
    gnd_esp_y = ESP_Y + 590 - 20
    s.poly([(B2X + BW - 14, Y_RAIL_BOT), (ESP_X - 48, Y_RAIL_BOT),
            (ESP_X - 48, gnd_esp_y), (ESP_X + 28, gnd_esp_y)],
           stroke=COLOR["gnd"], sw=2.6, layer="wires")
    s.jdot(B2X + BW - 14, Y_RAIL_BOT, COLOR["gnd"], 3.5)
    s.tag((B2X + BW + ESP_X - 48) / 2, Y_RAIL_BOT - 12, "GND comun", COLOR["gnd"], size=8.5, w=68)


# ---------------------------------------------------------------------------
# Leyenda superior y ficha de componentes ampliados
# ---------------------------------------------------------------------------
def draw_top_legend(s: SVG):
    items = [
        ("BCD (D, C, B, A)", COLOR["bcd"]),
        ("Negaciones (~C, ~B, ~A)", COLOR["inv"]),
        ("XOR / XNOR (X1..X3)", COLOR["xor"]),
        ("AND (P1..P7)", COLOR["and"]),
        ("OR intermedios (t1..t7)", COLOR["tmp"]),
        ("Segmentos (SEG_A..G)", COLOR["seg"]),
        ("+5 V", COLOR["power"]),
        ("GND", COLOR["gnd"]),
    ]
    total_w = sum(72 + len(t) * 6.5 for t, _ in items) + 16
    lx = (W - total_w) / 2
    ly = 78
    s.rect(lx, ly - 15, total_w, 28, fill="#ffffff", stroke="#cbd5e1", sw=1, rx=6, layer="bg")
    cur_x = lx + 18
    for text, col in items:
        s.line(cur_x, ly - 1, cur_x + 26, ly - 1, col, 4.0, layer="labels")
        s.jdot(cur_x + 13, ly - 1, col, 3.5)
        s.text(cur_x + 34, ly + 3, text, 10.5, "#1e293b", anchor="start", weight="bold", layer="labels")
        cur_x += 72 + len(text) * 6.5


def draw_symbol_legend(s: SVG):
    """Leyenda de simbolos: que significa un punto y un cruce de cables."""
    ly = 78
    s.rect(50, ly - 14, 660, 28, fill="#ffffff", stroke="#cbd5e1", sw=1, rx=6, layer="bg")
    # Nodo: dos cables de distinto color unidos por un punto
    s.line(80, ly, 150, ly, COLOR["power"], 3.0, layer="labels")
    s.line(150, ly, 150, ly - 24, COLOR["inv"], 3.0, layer="labels")
    s.jdot(150, ly, COLOR["power"], 3.5)
    s.text(162, ly + 3, "nodo = cables unidos (conexion)", 10.5, "#1e293b",
           anchor="start", weight="bold", layer="labels")
    # Cruce: dos cables que se cruzan sin punto (no conectados)
    s.line(410, ly, 480, ly, COLOR["power"], 3.0, layer="labels")
    s.line(445, ly - 24, 445, ly + 24, COLOR["inv"], 3.0, layer="labels")
    s.text(492, ly + 3, "cruce = sin conexion", 10.5, "#1e293b",
           anchor="start", weight="bold", layer="labels")


def ficha_card(s: SVG, x: float, y: float, w: float, h: float, title: str):
    s.rect(x + 2, y + 3, w, h, fill="#000000", op=0.05, rx=8, layer="bg")
    s.rect(x, y, w, h, fill="#ffffff", stroke="#cbd5e1", sw=1.2, rx=8, layer="bg")
    s.rect(x, y, w, 28, fill="#e8eef5", stroke="none", rx=8, layer="bg")
    s.rect(x, y + 18, w, 10, fill="#e8eef5", layer="bg")
    s.text(x + w / 2, y + 19, title, 12, "#33445a", weight="bold", layer="labels")


def draw_ficha(s: SVG, y0: float):
    fw = W - 80
    s.rect(40, y0, fw, 320, fill="#ffffff", stroke="#b9c2cc", sw=1.5, rx=8, layer="bg")
    s.text(60, y0 + 25, "FICHA DE COMPONENTES — referencia rapida de montaje", 14.5, "#1e293b",
           anchor="start", weight="bold", layer="labels")
    cards = [
        "DIP 14 pines (74LS)",
        "DIP switch 4 posiciones",
        "Display 7 segmentos (CC)",
        "Codigo de resistencias",
        "Capacitor 104 / Fuente 5 V",
        "ESP32 DevKit",
    ]
    cw = (fw - 40 - 5 * 16) / 6
    cy, ch = y0 + 42, 260
    xs = [60 + i * (cw + 16) for i in range(6)]
    for title, xx in zip(cards, xs):
        ficha_card(s, xx, cy, cw, ch, title)

    # 1. DIP
    cx0, cy0 = xs[0] + cw / 2, cy + 132
    bw, bh = 210, 99
    s.image(cx0 - bw / 2, cy0 - bh / 2, bw, bh, "74LS04.svg")
    s.text(cx0, cy0 - bh / 2 - 26, "U1 — 74LS04 (ejemplo)", 11, "#33445a", weight="bold")
    for i in range(7):
        px = cx0 - 90 + i * 30
        s.text(px, cy0 - bh / 2 - 8, str(14 - i), 9, "#37424f", weight="bold")
        s.text(px, cy0 + bh / 2 + 14, str(i + 1), 9, "#37424f", weight="bold")
    s.tag(cx0 - 90, cy0 - bh / 2 - 26, "+5V", COLOR["power"], size=8.5)
    s.tag(cx0 + 90, cy0 + bh / 2 + 30, "GND", COLOR["gnd"], size=8.5)
    s.text(cx0, cy + 244, "muesca a la IZQ.: pin 1 abajo-izquierda", 9, "#64748b")

    # 2. DIP switch
    cx1, cy1 = xs[1] + cw / 2, cy + 135
    sw_w = 160
    s.rect(cx1 - sw_w / 2, cy1 - 56, sw_w, 112, fill="url(#chipBody)", stroke="#0d0f13", sw=1.4, rx=5)
    s.text(cx1, cy1 - 34, "DIP SWITCH 4", 12, "#eef2f7", weight="bold")
    for i, name in enumerate(("D", "C", "B", "A")):
        px = cx1 - 54 + i * 36
        s.rect(px - 10, cy1 - 20, 20, 40, fill="#e6e9ee", stroke="#7b848f", sw=0.8, rx=3)
        s.rect(px - 8, cy1 - 16 + (14 if i % 2 else 0), 16, 12, fill="#4d5663", rx=2)
        s.text(px, cy1 - 23, "ON", 7, "#94a3b8")
        s.text(px, cy1 + 40, name, 12, color_of(name), weight="bold")
    s.text(cx1, cy + 244, "arriba: +5 V · abajo: D,C,B,A + R 10 k a GND", 9, "#64748b")

    # 3. Display
    cx2, cy2 = xs[2] + cw / 2, cy + 130
    dh = 140
    dw = dh * (34.632 / 52.92)
    s.image(cx2 - dw / 2, cy2 - dh / 2, dw, dh, "display_7seg.svg")
    for i, (num, net) in enumerate([("10", "g"), ("9", "f"), ("8", "GND"), ("7", "a"), ("6", "b")]):
        px = cx2 - dw * 0.4 + i * dw * 0.2
        s.text(px, cy2 - dh / 2 - 4, num, 8, "#334155", weight="bold")
    for i, (num, net) in enumerate([("1", "e"), ("2", "d"), ("3", "GND"), ("4", "c"), ("5", "DP")]):
        px = cx2 - dw * 0.4 + i * dw * 0.2
        s.text(px, cy2 + dh / 2 + 12, num, 8, "#334155", weight="bold")
        s.text(px, cy2 + dh / 2 + 25, net, 8.5,
               COLOR["seg"] if net in "abcdeffg" else "#64748b", weight="bold")
    s.text(cx2, cy + 244, "pines 3 y 8 a GND · pin 5 (DP) libre", 9, "#64748b")

    # 4. Resistencias
    for i, (val, role) in enumerate([
        ("330 Ω", "limitadora display (×7)"),
        ("10 kΩ", "pull-down DIP (×4)"),
        ("1 kΩ", "divisor entrada (×7)"),
        ("2.2 kΩ", "divisor a GND (×7)"),
    ]):
        ry = cy + 68 + i * 44
        s.image(xs[3] + 28, ry - 11, 100, 22, "resistor.svg")
        s.text(xs[3] + 140, ry - 1, val, 11.5, "#1e293b", anchor="start", weight="bold")
        s.text(xs[3] + 140, ry + 13, role, 9, "#64748b", anchor="start")
    s.text(xs[3] + cw / 2, cy + 244, "todas a 1/4 W (5 % o 1 %)", 9, "#64748b")

    # 5. Capacitor y fuente
    px4 = xs[4] + 95
    draw_capacitor(s, px4, cy + 87, escala=2.4, patas=21.6)
    s.text(px4, cy + 154, "104 = 0.1 µF", 10.5, "#1e293b", weight="bold")
    s.image(xs[4] + cw - 130, cy + 36, 95, 185, "fuente.svg")
    s.text(xs[4] + cw / 2, cy + 244, "1 capacitor entre p14 y p7 en cada chip", 9, "#64748b")

    # 6. ESP32
    ex, ey = xs[5] + cw / 2, cy + 142
    s.rect(ex - 72, ey - 102, 144, 188, fill="url(#pcb)", stroke="#0d1b2a", sw=1.5, rx=8)
    s.rect(ex - 52, ey - 88, 104, 52, fill="url(#metal)", stroke="#737c86", sw=1, rx=3)
    s.text(ex, ey - 58, "ESP32", 11, "#1a222b", weight="bold")
    s.rect(ex - 20, ey - 110, 40, 12, fill="#a9b2bd", stroke="#6d7681", sw=1, rx=2)
    for i, (g, n) in enumerate([("36", "A"), ("39", "B"), ("34", "C"), ("35", "D"),
                                ("32", "E"), ("33", "F"), ("25", "G")]):
        yy = ey - 22 + i * 16
        s.circle(ex - 58, yy, 3.2, fill="#d9dde3")
        s.text(ex - 48, yy + 3, f"GPIO {g} → SEG_{n}", 8.5, "#e2e8f0", anchor="start")
    s.text(ex, cy + 244, "GND comun (nunca +5 V a 3V3/VIN)", 9, COLOR["power"], weight="bold")


# ---------------------------------------------------------------------------
# Verificacion de integridad de conexiones
# ---------------------------------------------------------------------------
def verify_netlist():
    """Comprueba que todos los pines y rutas coinciden exactamente con context2.txt."""
    expected_counts = {
        "U1": 14, "U2": 14, "U3": 14, "U4": 14,
        "U5": 14, "U6": 14, "U7": 14, "U8": 14,
        "DISP": 10, "DIP": 8,
    }
    for comp, count in expected_counts.items():
        actual = sum(1 for (c, _p) in PIN_POS if c == comp)
        assert actual == count, f"{comp}: esperados {count} pines, encontrados {actual}"

    # Comprueba que cada pin declarado en las tablas de rutas pertenece a esa red
    expected_nets = {
        "D": [("DIP", "D"), ("U4", 1), ("U5", 9), ("U6", 4), ("U7", 1)],
        "C": [("DIP", "C"), ("U1", 1), ("U8", 1), ("U8", 9), ("U2", 12), ("U3", 9), ("U4", 12)],
        "B": [("DIP", "B"), ("U1", 3), ("U8", 4), ("U8", 10), ("U2", 5), ("U2", 9), ("U4", 2)],
        "A": [("DIP", "A"), ("U1", 5), ("U8", 2), ("U8", 5), ("U3", 2), ("U5", 2)],
        "~C": [("U1", 2), ("U2", 1), ("U2", 4), ("U4", 9)],
        "~B": [("U1", 4), ("U2", 13), ("U3", 4), ("U4", 13)],
        "~A": [("U1", 6), ("U2", 2), ("U2", 10), ("U3", 5), ("U3", 10)],
        "X1r": [("U8", 3), ("U1", 9)],
        "X2r": [("U8", 6), ("U1", 11)],
        "X1": [("U1", 8), ("U4", 5)],
        "X2": [("U1", 10), ("U4", 10)],
        "X3": [("U8", 8), ("U7", 2)],
        "P1": [("U2", 3), ("U5", 4)],
        "P2": [("U2", 6), ("U5", 12)],
        "P3": [("U2", 8), ("U5", 5), ("U7", 5)],
        "P4": [("U2", 11), ("U3", 1), ("U6", 9)],
        "P5": [("U3", 3), ("U5", 13)],
        "P6": [("U3", 6), ("U6", 5)],
        "P7": [("U3", 8), ("U6", 10)],
        "t1": [("U4", 3), ("U4", 4)],
        "t2": [("U4", 11), ("U5", 1)],
        "t3": [("U5", 8), ("U6", 1)],
        "t4": [("U5", 11), ("U6", 2)],
        "t5": [("U6", 6), ("U6", 12)],
        "t6": [("U6", 8), ("U6", 13)],
        "t7": [("U7", 3), ("U7", 4)],
        "SEG_A": [("U4", 6), ("DISP", 7)],
        "SEG_B": [("U4", 8), ("DISP", 6)],
        "SEG_C": [("U5", 3), ("DISP", 4)],
        "SEG_D": [("U6", 3), ("DISP", 2)],
        "SEG_E": [("U5", 6), ("U5", 10), ("DISP", 1)],
        "SEG_F": [("U6", 11), ("DISP", 9)],
        "SEG_G": [("U7", 6), ("DISP", 10)],
        "GND": [("DISP", 3), ("DISP", 8)],
    }
    for net, endpoints in expected_nets.items():
        for comp, pin in endpoints:
            assert PIN_NET[(comp, pin)] == net, (
                f"Mismatch en ({comp}, {pin}): esperado {net}, en tabla {PIN_NET[(comp, pin)]}"
            )


def build(paso_max: int | None = None) -> SVG:
    """Construye el mapa. Con `paso_max` genera el diagrama progresivo de ese paso."""
    register_all_pins()
    verify_netlist()

    s = SVG(W, H)
    s.paso_max = paso_max

    if paso_max is not None:
        titulo = next(t for n, t, _ in PASOS_MONTAJE if n == paso_max)
        s.text(W / 2, 30, f"Paso {paso_max} de {len(PASOS_MONTAJE)} — {titulo}",
               22, "#0f172a", weight="bold", layer="labels")
        s.text(W / 2, 50,
               "Lo ya cableado se ve atenuado; el paso actual a color · Secuencia completa en project/assembling-guide.md",
               11.8, "#475569", layer="labels")
    else:
        s.text(W / 2, 32, "Mapa fisico de protoboard — Decodificador BCD a 7 segmentos (74LS) + ESP32",
               21, "#0f172a", weight="bold", layer="labels")
        s.text(W / 2, 52,
               "Ubicacion orientativa · Las franjas verticales indican continuidad interna de la protoboard · C1..C8 (104) acoplan p14 (+5V) y p7 (GND) de cada chip",
               11.8, "#475569", layer="labels")

    draw_top_legend(s)
    draw_symbol_legend(s)

    # Encabezados de bloque sobre toda la zona de trabajo (sin cruces de cables)
    for bx, w_box, title in (
        (B1X, BW, "PROTOBOARD 1 — Entradas BCD · NOT/XOR (U1, U8) · AND (U2, U3) · Display 7-seg"),
        (B2X, BW, "PROTOBOARD 2 — Sumas OR (U4..U7) · Divisores 5 V → 3.3 V"),
        (ESP_X, ESP_W, "MICROCONTROLADOR — Lectura 3.3 V"),
    ):
        s.rect(bx, 102, w_box, 24, fill="#eef2f6", stroke="#cbd5e1", sw=1, rx=5, layer="bg")
        s.text(bx + w_box / 2, 118, title, 11.5, "#1e293b", weight="bold", layer="labels")

    draw_breadboard(s, B1X, "PROTOBOARD 1", "")
    draw_breadboard(s, B2X, "PROTOBOARD 2", "")

    # ---- Paso 1: colocar los componentes (siempre a opacidad plena) ------
    s.paso = 0
    draw_source_body(s)
    draw_resistors(s)
    draw_dip_switch(s, B1X, DIP_COL)
    for bx, scol, ref, part, up_nets, lo_nets in CHIPS_SPEC:
        draw_chip(s, bx, scol, ref, part, up_nets, lo_nets)
    draw_display(s, B1X, DISP_COL)
    draw_esp32(s, ESP_X, ESP_Y)

    # ---- Pasos 2..7: cableado -------------------------------------------
    draw_wires(s)

    s.paso = 0
    draw_ficha(s, 1080)

    s.text(W / 2, H - 14,
           "Iconos Fritzing (CC BY-SA 3.0): integrados, display, resistencias y fuente — condensador 104, DIP switch y ESP32: SVG propio",
           9.5, "#64748b", layer="labels")
    # Etiquetas de bus SEG_A..G y verificacion
    return s


if __name__ == "__main__":
    out = Path(__file__).with_name("mapa_protoboard.svg")
    build().save(out)
    print(f"Generado: {out}")
