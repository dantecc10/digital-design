#!/usr/bin/env python3
"""
Genera el mapa fisico de protoboard (estilo Tinkercad breadboard view) del
decodificador BCD -> 7 segmentos con 74LS + ESP32.

Fuente de verdad: project/context2.txt.
La ubicacion de los componentes es ORIENTATIVA (el guia no fija filas ni
columnas); la netlist pin a pin es exacta y esta en esquematico_conexiones.md.

Salida: project/mapa_protoboard.svg
   dot/inkscape no son necesarios: se escribe SVG con stdlib.

Uso:
    python3 project/generar_mapa_protoboard.py
"""

import base64
from pathlib import Path

SVG_DIR = Path(__file__).with_name("svgs")
_EMBED = {}


def embed(name):
    """Data URI de una pieza Fritzing (CC BY-SA 3.0), cacheada."""
    if name not in _EMBED:
        raw = (SVG_DIR / name).read_bytes()
        _EMBED[name] = "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii")
    return _EMBED[name]

# ---------------------------------------------------------------------------
# Configuracion general
# ---------------------------------------------------------------------------
PITCH = 20                    # paso entre columnas de la protoboard
COLS = 63                     # columnas por protoboard (full-size)
BW = COLS * PITCH             # ancho de una protoboard
BH = 340                      # alto de una protoboard
B1X, B2X = 40, 1340           # origen x de cada protoboard
BY = 190                      # origen y comun
ESP_X, ESP_Y = 2680, 190      # ESP32 fuera de las protoboards

W, H = 3160, 1210

# colores por red (misma paleta del esquematico general)
COLOR = {
    "power": "#d62828", "gnd": "#55637a",
    "bcd": "#178a4b", "inv": "#8a4fc0", "xor": "#e08a00",
    "and": "#008f9c", "tmp": "#8a8a8a", "seg": "#c2187a",
    "neutral": "#4a4a4a",
}
NET_COLOR = {}
for n in ("D", "C", "B", "A"):
    NET_COLOR[n] = COLOR["bcd"]
for n in ("~C", "~B", "~A"):
    NET_COLOR[n] = COLOR["inv"]
for n in ("X1", "X2", "X3", "X1r", "X2r"):
    NET_COLOR[n] = COLOR["xor"]
for n in ("P1", "P2", "P3", "P4", "P5", "P6", "P7"):
    NET_COLOR[n] = COLOR["and"]
for n in ("t1", "t2", "t3", "t4", "t5", "t6", "t7"):
    NET_COLOR[n] = COLOR["tmp"]
for n in ("SEG_A", "SEG_B", "SEG_C", "SEG_D", "SEG_E", "SEG_F", "SEG_G"):
    NET_COLOR[n] = COLOR["seg"]
NET_COLOR["+5V"] = COLOR["power"]
NET_COLOR["GND"] = COLOR["gnd"]


def color_of(net):
    return NET_COLOR.get(net, COLOR["neutral"])


# ---------------------------------------------------------------------------
# Utilidades SVG (stdlib)
# ---------------------------------------------------------------------------
class SVG:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = []

    def add(self, s):
        self.p.append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0, op=1):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                 f'rx="{rx:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'opacity="{op}"/>')

    def circle(self, x, y, r, fill="none", stroke="none", sw=1):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"/>')

    def ellipse(self, x, y, rx, ry, fill="none", stroke="none", sw=1):
        self.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def image(self, x, y, w, h, name, preserve="none", rotate=None):
        href = f'{embed(name)}'
        if rotate is None:
            self.add(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                     f'preserveAspectRatio="{preserve}" xlink:href="{href}" href="{href}"/>')
        else:
            cxr, cyr = rotate
            self.add(f'<g transform="rotate(90 {cxr:.1f} {cyr:.1f})">'
                     f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                     f'preserveAspectRatio="{preserve}" xlink:href="{href}" href="{href}"/></g>')

    def line(self, x1, y1, x2, y2, stroke="black", sw=2, dash=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d} '
                 f'opacity="{op}"/>')

    def poly(self, pts, stroke="black", sw=2, fill="none", dash=None, op=1):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<polyline points="{p}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{d} '
                 f'opacity="{op}"/>')

    def text(self, x, y, s, size=11, fill="#222", anchor="middle",
             weight="normal", rotate=None, family="Helvetica, Arial, sans-serif"):
        t = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
        esc = (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
                 f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{t}>{esc}</text>')

    def tag(self, x, y, s, color, size=8, w=None):
        """Etiqueta de red con fondo blanco, centrada en (x, y)."""
        label = str(s)
        tw = w if w else max(18, size * 0.62 * len(label) + 8)
        self.rect(x - tw / 2, y - size * 0.85, tw, size * 1.7,
                  fill="#ffffff", stroke=color, sw=0.8, rx=3)
        self.text(x, y + size * 0.35, label, size=size, fill=color, weight="bold")

    def save(self, path):
        defs = (
            '<defs>'
            '<linearGradient id="chipBody" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#414852"/><stop offset="0.45" stop-color="#23282f"/>'
            '<stop offset="1" stop-color="#12161b"/></linearGradient>'
            '<linearGradient id="metal" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#8e969f"/><stop offset="0.45" stop-color="#e2e7ec"/>'
            '<stop offset="1" stop-color="#8e969f"/></linearGradient>'
            '<radialGradient id="lens" cx="0.5" cy="0.4" r="0.85">'
            '<stop offset="0" stop-color="#3a1418"/><stop offset="1" stop-color="#170608"/></radialGradient>'
            '<linearGradient id="pcb" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#274669"/><stop offset="1" stop-color="#15253a"/></linearGradient>'
            '</defs>\n'
        )
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">\n' + defs +
                '<rect width="100%" height="100%" fill="#fbfcfd"/>\n')
        Path(path).write_text(head + "\n".join(self.p) + "\n</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Geometria de la protoboard
# ---------------------------------------------------------------------------
def cx(board_x, col):
    """Centro de la columna `col` (1..COLS)."""
    return board_x + (col - 1) * PITCH + PITCH / 2


Y_RAIL_TOP = BY + 28
Y_RAIL_BOT = BY + 312
Y_UPPER = BY + 150          # fila e (pines superiores de los DIP)
Y_LOWER = BY + 210          # fila f (pines inferiores de los DIP)
Y_TOPBUS = BY - 28          # carril de cables por encima de las placas
Y_BOTBUS = BY + BH + 42     # carril de cables por debajo de las placas


def draw_breadboard(s, x0, name):
    s.rect(x0, BY, BW, BH, fill="#f8f9fa", stroke="#b9c2cc", sw=2, rx=8)
    # rieles de alimentacion
    s.line(x0 + 12, Y_RAIL_TOP, x0 + BW - 12, Y_RAIL_TOP, "#d62828", 4)
    s.line(x0 + 12, Y_RAIL_BOT, x0 + BW - 12, Y_RAIL_BOT, "#2b5fd9", 4)
    for c in range(1, COLS + 1):
        x = cx(x0, c)
        if c % 5 == 1:
            s.line(x - 4, Y_RAIL_TOP - 7, x - 4, Y_RAIL_TOP + 7, "#d62828", 1.5)
            s.line(x - 4, Y_RAIL_BOT - 7, x - 4, Y_RAIL_BOT + 7, "#2b5fd9", 1.5)
        for y in (BY + 70, BY + 90, BY + 110, BY + 130, BY + 150,
                  BY + 210, BY + 230, BY + 250, BY + 270, BY + 290):
            s.circle(x, y, 2.6, fill="#dfe3e8", stroke="#c3c9d0", sw=0.5)
        if c % 5 == 0 or c == 1:
            s.text(x, BY + 331, str(c), 8, "#7a828c")
    # canal central
    s.rect(x0 + 8, BY + 170, BW - 16, 20, fill="#eceff3", stroke="#d7dce2", sw=0.5)
    s.text(x0 + BW / 2, BY + 20, name, 14, "#33445a", weight="bold")
    s.text(x0 + 22, Y_RAIL_TOP - 10, "+", 15, "#d62828", weight="bold")
    s.text(x0 + BW - 22, Y_RAIL_TOP - 10, "+", 15, "#d62828", weight="bold")
    s.text(x0 + 22, Y_RAIL_BOT + 20, "-", 15, "#2b5fd9", weight="bold")
    s.text(x0 + BW - 22, Y_RAIL_BOT + 20, "-", 15, "#2b5fd9", weight="bold")


def draw_rail_bridge(s, x1, x2, y, color):
    s.line(x1, y, x2, y, color, 5)
    s.text((x1 + x2) / 2, y - 10, "puente", 9, color)


# ---------------------------------------------------------------------------
# Componentes
# ---------------------------------------------------------------------------
def chip_pin(board_x, col, upper):
    return cx(board_x, col), (Y_UPPER if upper else Y_LOWER)


def draw_chip(s, board_x, col, label, part, up_nets, lo_nets):
    """DIP de 14 pines cruzando el canal, muesca a la izquierda, pin 1 abajo izq.

    up_nets: net de los pines 14,13,12,11,10,9,8 (de izquierda a derecha)
    lo_nets: net de los pines 1..7 (de izquierda a derecha)
    """
    x = cx(board_x, col) - PITCH / 2 + 3
    w = 7 * PITCH - 6
    # pieza real de la libreria Fritzing (vista breadboard, 700x330)
    s.image(x, Y_UPPER - 3, w, 66, part.split()[0] + ".svg")
    s.text(x + w / 2, BY + 62, label, 9, "#33445a", weight="bold")
    nums_up = [14, 13, 12, 11, 10, 9, 8]
    nums_lo = list(range(1, 8))
    for i, net in enumerate(up_nets):
        px, py = chip_pin(board_x, col + i, True)
        s.text(px, py - 12, str(nums_up[i]), 8, "#37424f", weight="bold")
        if net and net not in ("libre",):
            s.tag(px, Y_UPPER - (40 if i % 2 == 0 else 56), net, color_of(net), size=7.5)
    for i, net in enumerate(lo_nets):
        px, py = chip_pin(board_x, col + i, False)
        s.text(px, py + 18, str(nums_lo[i]), 8, "#37424f", weight="bold")
        if net and net not in ("libre",):
            s.tag(px, Y_LOWER + (34 if i % 2 == 0 else 50), net, color_of(net), size=7.5)
    # alimentacion y desacoplo
    p14x, _ = chip_pin(board_x, col, True)
    p7x, _ = chip_pin(board_x, col + 6, False)
    s.line(p14x, Y_UPPER - 8, p14x, Y_RAIL_TOP, COLOR["power"], 1.5)
    s.line(p7x, Y_LOWER + 8, p7x, Y_RAIL_BOT, COLOR["gnd"], 1.5)
    draw_capacitor(s, x + w + 13, BY + 190, "104")


def draw_capacitor(s, x, y, label):
    """Capacitor ceramico Fritzing (disco azul) con patas."""
    s.image(x - 16, y - 22, 32, 42, "capacitor.svg")
    s.text(x, y + 27, "0.1 uF " + label, 7, "#33445a")


def draw_dip_switch(s, board_x, col):
    x = cx(board_x, col) - 8
    w = 4 * PITCH - 4
    y, h = BY + 128, 84
    s.rect(x + 2, y + 3, w, h, fill="#000000", op=0.12, rx=4)
    s.rect(x, y, w, h, fill="url(#chipBody)", stroke="#0d0f13", sw=1.5, rx=4)
    s.text(x + w / 2, y + 12, "DIP SWITCH 4", 9.5, "#eef2f7", weight="bold")
    for i, name in enumerate(("D", "C", "B", "A")):
        px = cx(board_x, col + i)
        # pin superior hacia +5V
        s.rect(px - 4, Y_UPPER - 8, 8, 16, fill="url(#metal)", stroke="#7b848e", sw=0.5, rx=1)
        s.line(px, Y_UPPER - 8, px, Y_RAIL_TOP, COLOR["power"], 1.5)
        s.text(px, Y_UPPER - 16, str(i + 1), 8, COLOR["power"], weight="bold")
        # conmutador deslizante con palanca
        s.rect(px - 8, BY + 155, 16, 26, fill="#e6e9ee", stroke="#7b848f", sw=0.8, rx=2)
        s.rect(px - 6, BY + 158 + (8 if i % 2 else 0), 12, 8,
               fill="#4d5663", stroke="#2c333c", sw=0.6, rx=1.5)
        s.text(px, BY + 151, "ON", 5.5, "#8b949e")
        # pin inferior (linea BCD)
        s.rect(px - 4, Y_LOWER - 8, 8, 16, fill="url(#metal)", stroke="#7b848e", sw=0.5, rx=1)
        s.tag(px, Y_LOWER + 36, name, COLOR["bcd"], size=8.5, w=16)
        # resistencia pull-down 10 k hacia GND
        draw_resistor(s, px, Y_LOWER + 62, vertical=True, value="10 k", size=30)
        s.line(px, Y_LOWER + 68, px, Y_RAIL_BOT, COLOR["gnd"], 1.3)


RES_BANDS = {
    "330": ("#e67e22", "#e67e22", "#b5651d", "#c0c0c0"),
    "10 k": ("#b5651d", "#000000", "#f39c12", "#c0c0c0"),
    "1 k": ("#b5651d", "#000000", "#e67e22", "#c0c0c0"),
    "2.2 k": ("#e67e22", "#e67e22", "#e67e22", "#c0c0c0"),
}


def draw_resistor(s, x, y, vertical=False, value="330", bands=None, size=30):
    """Resistencia de montaje axial: cuerpo beige con 4 bandas y patas metalicas."""
    bands = bands or RES_BANDS.get(value, RES_BANDS["330"])
    if vertical:
        s.line(x, y - size / 2 - 9, x, y - size / 2, "#9aa3ad", 1.4)
        s.line(x, y + size / 2, x, y + size / 2 + 9, "#9aa3ad", 1.4)
        s.rect(x - 6, y - size / 2, 12, size, fill="#e8d9b5", stroke="#9c8a63", sw=0.9, rx=4)
        for k, b in enumerate(bands):
            yy = y - size / 2 + 5 + k * (size - 10) / 4
            s.line(x - 6, yy, x + 6, yy, b, 2.8)
        s.text(x + 10, y + 3, value, 7.5, "#4c545e", anchor="start")
    else:
        s.line(x - size / 2 - 9, y, x - size / 2, y, "#9aa3ad", 1.4)
        s.line(x + size / 2, y, x + size / 2 + 9, y, "#9aa3ad", 1.4)
        s.rect(x - size / 2, y - 6, size, 12, fill="#e8d9b5", stroke="#9c8a63", sw=0.9, rx=4)
        for k, b in enumerate(bands):
            xx = x - size / 2 + 5 + k * (size - 10) / 4
            s.line(xx, y - 6, xx, y + 6, b, 2.8)
        s.text(x, y - 10, value, 7.5, "#4c545e")


# poligonos de los 7 segmentos (coordenadas normalizadas, se escalan con k)
SEG_POLYS = {
    "a": [(-14, -27), (-10, -31), (10, -31), (14, -27), (10, -23), (-10, -23)],
    "b": [(13, -25), (17, -28), (21, -24), (21, -6), (17, -2), (13, -5)],
    "c": [(13, 5), (17, 2), (21, 6), (21, 24), (17, 28), (13, 25)],
    "d": [(-14, 27), (-10, 23), (10, 23), (14, 27), (10, 31), (-10, 31)],
    "e": [(-21, 6), (-17, 2), (-13, 5), (-13, 25), (-17, 28), (-21, 24)],
    "f": [(-21, -24), (-17, -28), (-13, -25), (-13, -5), (-17, -2), (-21, -6)],
    "g": [(-14, -2), (-10, -5), (10, -5), (14, -2), (10, 2), (-10, 2)],
}


def draw_7seg(s, scx, scy, k, on="abcdefg", color="#ff4d4d"):
    """Pinta los 7 segmentos rellenos (como un display real) y el punto decimal."""
    for name, pts in SEG_POLYS.items():
        col = color if name in on else "#5a2020"
        glow = [((scx + px * k), (scy + py * k)) for px, py in pts]
        s.poly(glow, fill=col, stroke=col, sw=0.8 * k)
    s.circle(scx + 24 * k, scy + 28 * k, 2.6 * k,
             fill=color if "." in on else "#5a2020")


def draw_display(s, board_x, col):
    """Display de 10 pines (5 arriba, 5 abajo) con lente y segmentos reales."""
    x = cx(board_x, col) - PITCH / 2 + 2
    w = 5 * PITCH - 4
    # display real de la libreria Fritzing (10 pines, 5 arriba / 5 abajo)
    s.image(cx(board_x, col + 2) - 23, Y_UPPER - 5, 46, 70, "display_7seg.svg")
    s.text(x + w / 2, BY + 258, "CATODO COMUN", 7, "#6b7684")
    # pines superiores: 10,9,8,7,6 ; inferiores: 1,2,3,4,5
    top = [("10", "G"), ("9", "F"), ("8", "GND"), ("7", "A"), ("6", "B")]
    bot = [("1", "E"), ("2", "D"), ("3", "GND"), ("4", "C"), ("5", "libre")]
    for i, (num, net) in enumerate(top):
        px = cx(board_x, col + i)
        s.text(px, Y_UPPER - 13, num, 7, "#37424f", weight="bold")
        if net != "libre":
            s.tag(px, Y_UPPER - (32 if i % 2 == 0 else 48), net, color_of(net), size=7)
    for i, (num, net) in enumerate(bot):
        px = cx(board_x, col + i)
        s.text(px, Y_LOWER + 17, num, 7, "#37424f", weight="bold")
        if net != "libre":
            s.tag(px, Y_LOWER + (32 if i % 2 == 0 else 48), net, color_of(net), size=7)
    s.text(x + w / 2, BY + 272, "pin 5 (DP) libre", 7, "#9fb0c4")


def draw_esp32(s, x, y):
    w, h = 390, 570
    s.rect(x, y, w, h, fill="#20354f", stroke="#0d1b2a", sw=2, rx=12)
    s.text(x + w / 2, y + 30, "ESP32 DevKit", 17, "#ffffff", weight="bold")
    # conector USB
    s.rect(x + w / 2 - 34, y - 16, 68, 34, fill="#a9b2bd", stroke="#6d7681", sw=1.5, rx=3)
    s.rect(x + w / 2 - 22, y - 8, 44, 18, fill="#5c6672")
    # modulo ESP32 con blindaje metalico y antenna de PCB
    s.rect(x + 55, y + 70, w - 110, 130, fill="#111820", stroke="#39495c", sw=1.5, rx=4)
    s.poly([(x + w - 108, y + 78), (x + w - 62, y + 78), (x + w - 62, y + 124),
            (x + w - 72, y + 124), (x + w - 72, y + 96), (x + w - 82, y + 96),
            (x + w - 82, y + 116), (x + w - 92, y + 116), (x + w - 92, y + 88),
            (x + w - 108, y + 88)], fill="none", stroke="#c9a24a", sw=2)
    s.rect(x + 66, y + 82, 180, 106, fill="url(#metal)", stroke="#737c86", sw=1, rx=3)
    s.text(x + 156, y + 140, "ESP32-WROOM", 13, "#1a222b", weight="bold")
    # cabecera derecha con taladros metalizados
    for i in range(14):
        hy = y + 250 + i * 20
        if hy > y + h - 40:
            break
        s.circle(x + w - 28, hy, 5, fill="#d9dde3", stroke="#8b939d", sw=0.7)
        s.circle(x + w - 28, hy, 2, fill="#b0762a")
    # GPIOs usados
    gpios = [
        ("36 (VP)", "SEG_A"), ("39 (VN)", "SEG_B"), ("34", "SEG_C"),
        ("35", "SEG_D"), ("32", "SEG_E"), ("33", "SEG_F"), ("25", "SEG_G"),
    ]
    s.text(x + 40, y + 245, "DIVISOR 5 V a 3.3 V", 9, "#9ec5ff", anchor="start")
    for i, (gpio, net) in enumerate(gpios):
        gy = y + 270 + i * 34
        s.circle(x + 28, gy, 5, fill="#d9dde3", stroke="#8b939d", sw=0.7)
        s.text(x + 42, gy + 4, gpio, 10, "#ffffff", anchor="start")
        s.tag(x + 118, gy, net, COLOR["seg"], size=8, w=62)
    opt = y + 530
    s.text(x + w / 2, opt, "Opcional: 26=D  27=C  14=B  13=A", 9, "#9ec5ff")
    s.circle(x + 28, y + h - 18, 5, fill="#d9dde3", stroke="#8b939d", sw=0.7)
    s.text(x + 42, y + h - 14, "GND (comun con protoboard)", 9, "#9ec5ff", anchor="start")


def draw_source(s, x, y):
    """Fuente de laboratorio con pantalla digital y bornes rojo/negro."""
    w, h = 280, 124
    s.rect(x + 3, y + 4, w, h, fill="#000000", op=0.12, rx=8)
    s.rect(x, y, w, h, fill="#eceff3", stroke="#9da8b4", sw=1.6, rx=8)
    s.rect(x + 12, y + 12, w - 24, 34, fill="#14231c", stroke="#33473c", sw=1, rx=3)
    s.text(x + 24, y + 35, "5.0 V", 18, "#7dff9b", anchor="start", weight="bold")
    s.text(x + w - 22, y + 35, "DC", 10, "#7dff9b", anchor="end")
    # perilla
    s.circle(x + w - 36, y + 82, 13, fill="#6b7480", stroke="#3f4853", sw=1)
    s.line(x + w - 36, y + 82, x + w - 30, y + 74, "#e3e8ee", 2)
    # bornes
    s.circle(x + 28, y + 84, 10, fill="#d62828", stroke="#8c1c1c", sw=1)
    s.text(x + 28, y + 88, "+", 13, "#ffffff", weight="bold")
    s.circle(x + 70, y + 84, 10, fill="#33404f", stroke="#111820", sw=1)
    s.text(x + 70, y + 88, "-", 13, "#ffffff", weight="bold")
    s.text(x + 92, y + 88, "FUENTE 5 V", 11, "#33445a", anchor="start", weight="bold")


# ---------------------------------------------------------------------------
# Cableado (rutas ortogonales con etiqueta de red)
# ---------------------------------------------------------------------------
def wire(s, pts, net, label=True, sw=2.2, label_pos=0):
    color = color_of(net)
    s.poly(pts, stroke=color, sw=sw)
    if label:
        i = min(label_pos, len(pts) - 2)
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        s.tag((x1 + x2) / 2, (y1 + y2) / 2 - 9, net, color, size=8)


def draw_wires(s):
    # puentes de rieles entre protoboards
    draw_rail_bridge(s, B1X + BW, B2X, Y_RAIL_TOP, COLOR["power"])
    draw_rail_bridge(s, B1X + BW, B2X, Y_RAIL_BOT, COLOR["gnd"])

    # buses D,C,B,A: desde el DIP switch (protoboard 1) hacia abajo, por el
    # carril inferior, y subida a los chips que consumen cada senal
    consumers = {
        "D": [(B1X, 8), (B2X, 3), (B2X, 13), (B2X, 23), (B2X, 33)],
        "C": [(B1X, 8), (B1X, 18), (B1X, 28), (B2X, 3), (B2X, 13), (B2X, 23)],
        "B": [(B1X, 8), (B1X, 18), (B1X, 28), (B2X, 3)],
        "A": [(B1X, 8), (B1X, 18), (B1X, 38), (B2X, 13), (B2X, 23)],
    }
    for i, net in enumerate(("D", "C", "B", "A")):
        sy = Y_LOWER + 118 + i * 16
        sx = cx(B1X, 2 + i)
        xend = cx(B2X, 39)
        wire(s, [(sx, sy), (xend, sy)], net, label=True, sw=1.6)
        s.line(sx, Y_LOWER + 7, sx, sy, color_of(net), 1.2)

    # U8 -> U1 (X1r, X2r): raw XOR -> entradas de inversion
    wire(s, [(cx(B1X, 24), Y_LOWER), (cx(B1X, 24), BY + 285),
             (cx(B1X, 13), BY + 285), (cx(B1X, 13), Y_UPPER)], "X1r")
    wire(s, [(cx(B1X, 21), Y_LOWER), (cx(B1X, 21), BY + 275),
             (cx(B1X, 11), BY + 275), (cx(B1X, 11), Y_UPPER)], "X2r")

    # U1 -> U2/U3 y U4/U5: negaciones (~C, ~B, ~A)
    for net, col in (("~C", 10), ("~B", 12), ("~A", 14)):
        sx = cx(B1X, col)
        wire(s, [(sx, Y_LOWER), (sx, Y_TOPBUS + 28),
                 (cx(B2X, 17), Y_TOPBUS + 28), (cx(B2X, 17), Y_UPPER)], net, sw=1.4)

    # P1..P7 desde U2/U3 hacia las OR de la protoboard 2
    products = [
        ("P1", B1X, 30, "bottom"), ("P2", B1X, 34, "bottom"),
        ("P3", B1X, 34, "top"), ("P4", B1X, 31, "top"),
        ("P5", B1X, 38, "bottom"), ("P6", B1X, 40, "bottom"),
        ("P7", B1X, 44, "top"),
    ]
    for i, (net, bx, col, side) in enumerate(products):
        sx = cx(bx, col)
        sy = Y_LOWER if side == "bottom" else Y_UPPER
        ty = Y_TOPBUS - 6 - i * 12
        wire(s, [(sx, sy), (sx, ty), (cx(B2X, 13 + i), ty),
                 (cx(B2X, 13 + i), Y_UPPER if i % 2 == 0 else Y_LOWER)], net, sw=1.4)

    # t2: U4 p11 -> U5 p1 ; t3, t4: U5 -> U6
    wire(s, [(cx(B2X, 6), Y_UPPER), (cx(B2X, 6), BY + 108),
             (cx(B2X, 13), BY + 108), (cx(B2X, 13), Y_LOWER)], "t2")
    wire(s, [(cx(B2X, 19), Y_UPPER), (cx(B2X, 19), BY + 118),
             (cx(B2X, 23), BY + 118), (cx(B2X, 23), Y_LOWER)], "t3")
    wire(s, [(cx(B2X, 16), Y_UPPER), (cx(B2X, 16), BY + 128),
             (cx(B2X, 24), BY + 128), (cx(B2X, 24), Y_LOWER)], "t4")

    # segmentos: desde U4..U7 bajamos al carril inferior, R 330 y al display
    seg_pins = {
        "SEG_A": (B2X, 8, "bottom", cx(B1X, 52)),
        "SEG_B": (B2X, 7, "upper", cx(B1X, 53)),
        "SEG_C": (B2X, 15, "bottom", cx(B1X, 54)),
        "SEG_D": (B2X, 25, "bottom", cx(B1X, 50)),
        "SEG_E": (B2X, 17, "bottom", cx(B1X, 49)),
        "SEG_F": (B2X, 27, "upper", cx(B1X, 51)),
        "SEG_G": (B2X, 36, "bottom", cx(B1X, 48)),
    }
    for i, (net, (bx, col, side, dx)) in enumerate(seg_pins.items()):
        sx = cx(bx, col)
        sy = Y_LOWER if side == "bottom" else Y_UPPER
        lane = Y_BOTBUS + 30 + i * 34
        wire(s, [(sx, sy), (sx, lane), (dx, lane), (dx, Y_LOWER + 10)], net, sw=1.8)
        # resistencia 330 Ohm en serie, cerca del display
        rx = (sx + dx) / 2
        draw_resistor(s, rx, lane, value="330")

    # divisores en la protoboard 2 (zona libre, columnas 44..61)
    div_cols = list(range(45, 61, 2))
    for i, (net, col) in enumerate(zip(seg_pins, div_cols)):
        sx = cx(B2X, 45 + i % 7)
        nx = cx(B2X, col)
        ny = BY + 95 if i % 2 == 0 else BY + 240
        wire(s, [(sx, Y_LOWER + 10), (sx, ny), (nx - 26, ny)], net, label=False, sw=1.4)
        draw_resistor(s, nx - 14, ny, value="1 k")
        s.line(nx, ny, nx, ny + 18, color_of(net), 1.5)
        s.circle(nx, ny + 18, 3, fill=color_of(net))
        draw_resistor(s, nx, ny + 38, vertical=True, value="2.2 k")
        s.line(nx, ny + 52, nx, Y_RAIL_BOT, COLOR["gnd"], 1.3)
        # cable hacia el ESP32
        wire(s, [(nx, ny + 18), (ESP_X - 12, ny + 18),
                 (ESP_X - 12, ESP_Y + 270 + i * 34), (ESP_X + 28, ESP_Y + 270 + i * 34)],
             net, label=False, sw=1.6)

    # GND comun protoboard -> ESP32
    s.poly([(B2X + BW - 20, Y_RAIL_BOT), (ESP_X - 60, Y_RAIL_BOT),
            (ESP_X - 60, ESP_Y + 552), (ESP_X + 28, ESP_Y + 552)],
           fill="none", stroke=COLOR["gnd"], sw=2.5)
    s.tag((ESP_X - 60 + B2X + BW) / 2, Y_RAIL_BOT - 12, "GND comun", COLOR["gnd"], size=9)


# ---------------------------------------------------------------------------
# Armado del SVG
# ---------------------------------------------------------------------------
def ficha_card(s, x, y, w, h, title):
    s.rect(x + 2, y + 3, w, h, fill="#000000", op=0.06, rx=8)
    s.rect(x, y, w, h, fill="#ffffff", stroke="#c4cdd6", sw=1.2, rx=8)
    s.rect(x, y, w, 28, fill="#e8eef5", stroke="none", rx=8)
    s.rect(x, y + 18, w, 10, fill="#e8eef5")
    s.text(x + w / 2, y + 19, title, 12, "#33445a", weight="bold")


def icon_dip(s, cx, cy, k, label="U1", part="74LS04"):
    """DIP real (Fritzing) ampliado con numeracion de pines."""
    bw, bh = 140 * k, 66 * k
    s.image(cx - bw / 2, cy - bh / 2, bw, bh, part.split()[0] + ".svg")
    s.text(cx, cy - bh / 2 - 22 * k, label + " — " + part, 11 * k, "#33445a", weight="bold")
    py_top, py_bot = cy - bh / 2 + 3 * k, cy + bh / 2 - 3 * k
    for i in range(7):
        px = cx - 60 * k + i * 20 * k
        s.text(px, py_top - 8 * k, str(14 - i), 7 * k, "#37424f", weight="bold")
        s.text(px, py_bot + 11 * k, str(i + 1), 7 * k, "#37424f", weight="bold")
    s.tag(cx - 60 * k, py_top - 24 * k, "+5V", COLOR["power"], size=7.5 * k)
    s.tag(cx + 60 * k, py_bot + 25 * k, "GND", COLOR["gnd"], size=7.5 * k)


def icon_switch(s, cx, cy, k):
    w = 96 * k
    x, y = cx - w / 2, cy - 34 * k
    s.rect(x, y, w, 68 * k, fill="url(#chipBody)", stroke="#0d0f13", sw=1.4, rx=3 * k)
    s.text(cx, y + 15 * k, "DIP SWITCH 4", 9 * k, "#eef2f7", weight="bold")
    for i, name in enumerate(("D", "C", "B", "A")):
        px = cx - 36 * k + i * 24 * k
        s.rect(px - 7 * k, y + 24 * k, 14 * k, 24 * k,
               fill="#e6e9ee", stroke="#7b848f", sw=0.8, rx=2 * k)
        s.rect(px - 5 * k, y + 27 * k + (8 * k if i % 2 else 0), 10 * k, 7 * k,
               fill="#4d5663", rx=1.5 * k)
        s.text(px, y + 22 * k, "ON", 5.5 * k, "#8b949e")
        s.text(px, y + 61 * k, name, 9 * k, COLOR["bcd"], weight="bold")
        s.rect(px - 3 * k, y - 7 * k, 6 * k, 8 * k, fill="url(#metal)", stroke="#7b848e", sw=0.4)


def icon_display(s, cx, cy, k):
    """Display real (Fritzing) ampliado con numeracion de pines."""
    h = 150 * k
    w = h * (34.632 / 52.92)
    x, y = cx - w / 2, cy - h / 2
    s.image(x, y, w, h, "display_7seg.svg")
    s.text(cx, y - 10 * k, "7-SEG CATODO COMUN", 8 * k, "#33445a", weight="bold")
    top = [("10", "g"), ("9", "f"), ("8", "GND"), ("7", "a"), ("6", "b")]
    bot = [("1", "e"), ("2", "d"), ("3", "GND"), ("4", "c"), ("5", "DP")]
    for i, (num, net) in enumerate(top):
        px = cx - w * 0.4 + i * w * 0.2
        s.text(px, y - 2 * k, num, 6.5 * k, "#37424f", weight="bold")
    for i, (num, net) in enumerate(bot):
        px = cx - w * 0.4 + i * w * 0.2
        s.text(px, y + h + 10 * k, num, 6.5 * k, "#37424f", weight="bold")
        s.text(px, y + h + 22 * k, net, 7 * k,
               color_of(net) if net != "DP" else "#8a8a8a", weight="bold")


def draw_ficha(s, y0):
    """Panel con los componentes ampliados y la leyenda de colores."""
    s.rect(40, y0, 3060, 360, fill="#ffffff", stroke="#b9c2cc", sw=1.5, rx=8)
    s.text(60, y0 + 24, "FICHA DE COMPONENTES — vistas ampliadas", 15, "#33445a",
           anchor="start", weight="bold")
    ley = [
        ("BCD D,C,B,A", COLOR["bcd"]), ("Negaciones", COLOR["inv"]),
        ("XOR/XNOR", COLOR["xor"]), ("AND P1..P7", COLOR["and"]),
        ("Segmentos", COLOR["seg"]), ("+5 V", COLOR["power"]),
        ("GND", COLOR["gnd"]),
    ]
    for i, (name, c) in enumerate(ley):
        xx = 60 + i * 430
        s.line(xx, y0 + 46, xx + 26, y0 + 46, c, 4)
        s.text(xx + 34, y0 + 50, name, 11, "#33445a", anchor="start")
    cards = [
        ("DIP 14 pines (74LS)", 0), ("DIP switch 4 posiciones", 1),
        ("Display 7 segmentos", 2), ("Resistencias", 3),
        ("Capacitor 104 / fuente", 4), ("ESP32 DevKit", 5),
    ]
    xs = [55 + i * 505 for i in range(6)]
    cy = y0 + 70
    ch = 270
    for (title, idx), xx in zip(cards, xs):
        ficha_card(s, xx, cy, 485, ch, title)
    # 1. DIP
    icon_dip(s, xs[0] + 242, cy + 140, 1.5, "U1", "74LS04")
    s.text(xs[0] + 242, cy + 245, "muesca a la IZQ.: pin 1 abajo-izquierda",
           9, "#6b7684")
    # 2. switch
    icon_switch(s, xs[1] + 242, cy + 140, 1.8)
    s.text(xs[1] + 242, cy + 245, "arriba: +5 V • abajo: D, C, B, A + R 10 k",
           9, "#6b7684")
    # 3. display
    icon_display(s, xs[2] + 242, cy + 135, 1.0)
    s.text(xs[2] + 242, cy + 250, "pins 3 y 8 a GND • pin 5 (DP) libre", 9, "#6b7684")
    # 4. resistencias reales (Fritzing)
    for i, val in enumerate(("330", "10 k", "1 k", "2.2 k")):
        ry = cy + 75 + i * 48
        s.image(xs[3] + 105, ry - 12, 120, 24, "resistor.svg")
        s.text(xs[3] + 245, ry + 4, val + " Ω", 12, "#33445a", anchor="start", weight="bold")
    s.text(xs[3] + 242, cy + 245, "4 bandas de color = valor", 9, "#6b7684")
    # 5. capacitor y fuente reales (Fritzing)
    px = xs[4] + 95
    s.image(px - 35, cy + 45, 70, 92, "capacitor.svg")
    s.text(px, cy + 165, "104 = 0.1 uF", 10, "#33445a", weight="bold")
    s.image(xs[4] + 175, cy + 35, 100, 195, "fuente.svg")
    s.text(xs[4] + 242, cy + 245, "cap. entre p14 y p7 de cada chip", 9, "#6b7684")
    # 6. ESP32
    ex, ey = xs[5] + 242, cy + 150
    s.rect(ex - 70, ey - 115, 140, 200, fill="url(#pcb)", stroke="#0d1b2a", sw=1.5, rx=8)
    s.rect(ex - 52, ey - 100, 104, 60, fill="url(#metal)", stroke="#737c86", sw=1, rx=3)
    s.text(ex, ey - 66, "ESP32", 11, "#1a222b", weight="bold")
    s.rect(ex - 20, ey - 124, 40, 14, fill="#a9b2bd", stroke="#6d7681", sw=1, rx=2)
    for i, (g, n) in enumerate((("36", "A"), ("39", "B"), ("34", "C"), ("35", "D"),
                                ("32", "E"), ("33", "F"), ("25", "G"))):
        yy = ey - 25 + i * 22
        s.circle(ex - 58, yy, 3.5, fill="#d9dde3")
        s.text(ex - 48, yy + 3, g + " → " + n, 9, "#dfe8f2", anchor="start")
    s.text(ex, cy + 250, "GND comun (nunca +5 V a 3V3/VIN)", 9, COLOR["power"])


def build():
    s = SVG(W, H)
    s.text(W / 2, 46, "Mapa fisico de protoboard - Decodificador BCD a 7 segmentos (74LS) + ESP32",
           22, "#1f2d3d", weight="bold")
    s.text(W / 2, 72, "Ubicacion ORIENTATIVA (el guia no fija filas/columnas). Netlist exacta: esquematico_conexiones.md",
           13, "#6b7684")

    # fuente real (Fritzing)
    s.image(40, 45, 100, 195, "fuente.svg")
    # alimentacion de la fuente a los rieles
    s.poly([(140, 180), (cx(B1X, 1), 180), (cx(B1X, 1), Y_RAIL_TOP)],
           fill="none", stroke=COLOR["power"], sw=3)
    s.poly([(140, 220), (cx(B1X, 1), 220), (cx(B1X, 1), Y_RAIL_BOT)],
           fill="none", stroke=COLOR["gnd"], sw=3)

    draw_breadboard(s, B1X, "PROTOBOARD 1")
    draw_breadboard(s, B2X, "PROTOBOARD 2")

    # componentes protoboard 1
    draw_dip_switch(s, B1X, 2)
    draw_chip(s, B1X, 8, "U1", "74LS04 (NOT)",
              ["+5V", None, None, "X2r", "X2", "X1r", "X1"],
              ["C", "~C", "B", "~B", "A", "~A", "GND"])
    draw_chip(s, B1X, 18, "U8", "74LS86 (XOR)",
              ["+5V", None, None, None, "B", "C", "X3"],
              ["C", "A", "X1r", "B", "A", "X2r", "GND"])
    draw_chip(s, B1X, 28, "U2", "74LS08 (AND)",
              ["+5V", "~B", "C", "P4", "~A", "B", "P3"],
              ["~C", "~A", "P1", "~C", "B", "P2", "GND"])
    draw_chip(s, B1X, 38, "U3", "74LS08 (AND)",
              ["+5V", None, None, None, "~A", "C", "P7"],
              ["P4", "A", "P5", "~B", "~A", "P6", "GND"])
    draw_display(s, B1X, 48)

    # componentes protoboard 2
    draw_chip(s, B2X, 3, "U4", "74LS32 (OR)",
              ["+5V", None, "C", "t2", "X2", "~C", "SEG_B"],
              ["D", "B", "t1", "t1", "X1", "SEG_A", "GND"])
    draw_chip(s, B2X, 13, "U5", "74LS32 (OR)",
              ["+5V", None, "P2", "t4", "SEG_E", "D", "t3"],
              ["t2", "A", "SEG_C", "P1", "P3", "SEG_E", "GND"])
    draw_chip(s, B2X, 23, "U6", "74LS32 (OR)",
              ["+5V", None, "t5", "SEG_F", "P7", "P4", "t6"],
              ["t3", "t4", "SEG_D", "D", "P6", "t5", "GND"])
    draw_chip(s, B2X, 33, "U7", "74LS32 (OR)",
              ["+5V", None, None, None, None, None, None],
              ["D", "X3", "t7", "t7", "P3", "SEG_G", "GND"])

    draw_esp32(s, ESP_X, ESP_Y)
    draw_wires(s)

    draw_ficha(s, 820)
    s.text(W / 2, 1200,
           "Iconos de componentes: libreria Fritzing (CC BY-SA 3.0) "
           "— Adr-hyng/74LS-Series-Fritzing-Parts y fritzing/fritzing-parts",
           9, "#6b7684")

    return s


if __name__ == "__main__":
    out = Path(__file__).with_name("mapa_protoboard.svg")
    build().save(out)
    print(f"Generado: {out}")
