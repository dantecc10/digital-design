#!/usr/bin/env python3
"""
Genera el esquematico logico por etapas (SVG) del decodificador
BCD -> 7 segmentos (74LS) + ESP32.

Fuente de verdad: project/context2.txt y project/esquematico_conexiones.md.
Salida: project/esquematico_conexiones.svg

Uso:
    python project/generar_esquematico.py
"""

from pathlib import Path

W, H = 1920, 1080

COLOR = {
    "power": "#d62828",
    "gnd":   "#4a5a70",
    "bcd":   "#178a4b",
    "inv":   "#7c3aed",
    "xor":   "#d97706",
    "and":   "#0284c7",
    "tmp":   "#64748b",
    "seg":   "#c2187a",
}


class SVG:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.layers = {"bg": [], "wires": [], "cards": [], "labels": []}

    def _add(self, layer: str, s: str):
        self.layers[layer].append(s)

    def rect(self, x, y, w, h, fill="#fff", stroke="none", sw=1.2, rx=8, op=1, layer="cards"):
        self._add(
            layer,
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>',
        )

    def line(self, x1, y1, x2, y2, stroke="#444", sw=2.0, dash=None, layer="wires"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self._add(
            layer,
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{d}/>',
        )

    def poly(self, pts, stroke="#444", sw=2.0, dash=None, layer="wires"):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self._add(
            layer,
            f'<polyline points="{p}" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{d}/>',
        )

    def arrow_right(self, x, y, color, size=6):
        self._add(
            "wires",
            f'<polygon points="{x:.1f},{y:.1f} {x-size*1.4:.1f},{y-size:.1f} {x-size*1.4:.1f},{y+size:.1f}" '
            f'fill="{color}"/>',
        )

    def arrow_down(self, x, y, color, size=6):
        self._add(
            "wires",
            f'<polygon points="{x:.1f},{y:.1f} {x-size:.1f},{y-size*1.4:.1f} {x+size:.1f},{y-size*1.4:.1f}" '
            f'fill="{color}"/>',
        )

    def arrow_up(self, x, y, color, size=6):
        self._add(
            "wires",
            f'<polygon points="{x:.1f},{y:.1f} {x-size:.1f},{y+size*1.4:.1f} {x+size:.1f},{y+size*1.4:.1f}" '
            f'fill="{color}"/>',
        )

    def jdot(self, x, y, color, r=4.0):
        self._add("wires", f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r+1:.1f}" fill="#ffffff"/>')
        self._add("wires", f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}"/>')

    def text(self, x, y, s, size=11, fill="#1e293b", anchor="middle", weight="normal", layer="labels"):
        esc = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self._add(
            layer,
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="Helvetica, Arial, sans-serif" '
            f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{esc}</text>',
        )

    def pill(self, x, y, s, color, size=9.5, w=None):
        tw = w if w else max(34, size * 0.58 * len(str(s)) + 14)
        th = size * 1.7
        self.rect(x - tw / 2, y - th / 2, tw, th, fill="#ffffff", stroke=color, sw=1.1, rx=4, layer="labels")
        self.text(x, y + size * 0.34, s, size=size, fill=color, weight="bold", layer="labels")

    def card(self, x, y, w, h, title, accent="#33507a", fill="#f8fafc", rows=None):
        self.rect(x + 2, y + 3, w, h, fill="#000000", op=0.06, rx=9, layer="cards")
        self.rect(x, y, w, h, fill=fill, stroke=accent, sw=1.6, rx=9, layer="cards")
        self.rect(x, y, w, 30, fill=accent, stroke="none", rx=9, layer="cards")
        self.rect(x, y + 20, w, 10, fill=accent, stroke="none", layer="cards")
        self.text(x + w / 2, y + 20, title, 12.5, "#ffffff", weight="bold", layer="labels")
        if rows:
            ry = y + 48
            for kind, left, right in rows:
                if kind == "sep":
                    self.line(x + 12, ry - 8, x + w - 12, ry - 8, "#cbd5e1", 1.0, layer="cards")
                    ry += 6
                elif kind == "note":
                    self.text(x + w / 2, ry, left, 10, "#475569", layer="labels")
                    ry += 19
                elif kind == "warn":
                    self.text(x + w / 2, ry, left, 10.5, "#b91c1c", weight="bold", layer="labels")
                    ry += 19
                else:
                    self.text(x + 14, ry, left, 10.5, "#334155", anchor="start", layer="labels")
                    if right:
                        self.text(x + w - 14, ry, right, 10.5, accent, anchor="end", weight="bold", layer="labels")
                    ry += 20

    def save(self, path: Path):
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            '<rect width="100%" height="100%" fill="#fbfcfd"/>\n'
        )
        body = []
        for name in ("bg", "wires", "cards", "labels"):
            body.append(f'<g id="layer-{name}">')
            body.extend(self.layers[name])
            body.append("</g>")
        path.write_text(head + "\n".join(body) + "\n</svg>\n", encoding="utf-8")


def build() -> SVG:
    s = SVG(W, H)

    # Titulo
    s.text(W / 2, 34, "Esquematico logico por etapas — Decodificador BCD a 7 segmentos (74LS) + ESP32",
           20, "#0f172a", weight="bold")
    s.text(W / 2, 56,
           "Flujo completo de senales de izquierda a derecha · Pinout y expresiones verificadas contra context2.txt",
           12, "#475569")

    # ------------------------------------------------------------------
    # Bloques por columna (5 columnas claras)
    # ------------------------------------------------------------------
    # Col 1: Alimentacion y DIP switch
    s.card(40, 120, 290, 235, "Fuente externa 5 V DC", COLOR["power"], "#fff8f8", [
        ("row", "+5 V → riel rojo", "protoboard 1 y 2"),
        ("row", "GND → riel azul", "tierra comun"),
        ("sep", "", ""),
        ("row", "Chips U1..U8 p14", "+5 V"),
        ("row", "Chips U1..U8 p7", "GND"),
        ("row", "Desacoplo (×8)", "0.1 µF (104)"),
        ("sep", "", ""),
        ("note", "Puente obligatorio: GND → ESP32", ""),
    ])

    s.card(40, 440, 290, 210, "Entradas — DIP Switch 4", COLOR["bcd"], "#f4fbf7", [
        ("row", "SW1 (peso 8)", "D"),
        ("row", "SW2 (peso 4)", "C"),
        ("row", "SW3 (peso 2)", "B"),
        ("row", "SW4 (peso 1)", "A"),
        ("sep", "", ""),
        ("row", "Pines 1..4 (arriba)", "+5 V"),
        ("row", "Pull-down D,C,B,A", "4 × 10 kΩ → GND"),
    ])

    # Col 2: U1 (NOT/XNOR) y U8 (XOR)
    s.card(430, 130, 320, 275, "Etapa 1 — U1 · 74LS04 (NOT)", COLOR["inv"], "#faf7ff", [
        ("note", "Inversores de entradas BCD:", ""),
        ("row", "p1 C → p2", "~C"),
        ("row", "p3 B → p4", "~B"),
        ("row", "p5 A → p6", "~A"),
        ("sep", "", ""),
        ("note", "Inversion de salidas XOR (XNOR):", ""),
        ("row", "p9 (de U8 p3) → p8", "X1 = ¬(C ⊕ A)"),
        ("row", "p11 (de U8 p6) → p10", "X2 = ¬(B ⊕ A)"),
        ("sep", "", ""),
        ("note", "Compuerta libre: p13 → p12", ""),
    ])

    s.card(430, 480, 320, 220, "Etapa 2 — U8 · 74LS86 (XOR)", COLOR["xor"], "#fffaf2", [
        ("row", "p1 C, p2 A → p3", "C ⊕ A (→ U1 p9)"),
        ("row", "p4 B, p5 A → p6", "B ⊕ A (→ U1 p11)"),
        ("row", "p9 C, p10 B → p8", "X3 = C ⊕ B"),
        ("sep", "", ""),
        ("note", "U8 alimenta a U1 (para X1, X2)", ""),
        ("note", "y envia X3 directo a U7 p2", ""),
        ("note", "Compuerta libre: p12, p13 → p11", ""),
    ])

    # Col 3: U2 y U3 (AND)
    s.card(850, 175, 310, 235, "Etapa 3a — U2 · 74LS08 (AND)", COLOR["and"], "#f2faff", [
        ("row", "p1 ~C, p2 ~A → p3", "P1 = ~C · ~A"),
        ("row", "p4 ~C, p5 B → p6", "P2 = ~C · B"),
        ("row", "p9 B, p10 ~A → p8", "P3 = B · ~A"),
        ("row", "p12 C, p13 ~B → p11", "P4 = C · ~B"),
        ("sep", "", ""),
        ("note", "P4 alimenta U3 p1 y U6 p9", ""),
        ("note", "P1..P3 van a sumas OR (U5, U7)", ""),
    ])

    s.card(850, 455, 310, 215, "Etapa 3b — U3 · 74LS08 (AND)", COLOR["and"], "#f2faff", [
        ("row", "p1 P4, p2 A → p3", "P5 = C · ~B · A"),
        ("row", "p4 ~B, p5 ~A → p6", "P6 = ~B · ~A"),
        ("row", "p9 C, p10 ~A → p8", "P7 = C · ~A"),
        ("sep", "", ""),
        ("note", "Compuerta libre: p12, p13 → p11", ""),
        ("note", "P5..P7 van a sumas OR (U5, U6)", ""),
    ])

    # Col 4: U4..U7 (OR)
    s.card(1260, 130, 340, 560, "Etapa 4 — U4..U7 · 74LS32 (OR)", COLOR["seg"], "#fff5fa", [
        ("note", "U4 — Segmentos a, b y parte de c:", ""),
        ("row", "p1 D, p2 B → p3(t1)→p4, p5 X1 → p6", "SEG_A"),
        ("row", "p9 ~C, p10 X2 → p8", "SEG_B"),
        ("row", "p12 C, p13 ~B → p11", "t2 (→ U5 p1)"),
        ("sep", "", ""),
        ("note", "U5 — Segmentos c, e y parte de d:", ""),
        ("row", "p1 t2, p2 A → p3", "SEG_C"),
        ("row", "p4 P1, p5 P3 → p6", "SEG_E"),
        ("row", "p9 D, p10 SEG_E → p8", "t3 (→ U6 p1)"),
        ("row", "p12 P2, p13 P5 → p11", "t4 (→ U6 p2)"),
        ("sep", "", ""),
        ("note", "U6 — Segmentos d y f:", ""),
        ("row", "p1 t3, p2 t4 → p3", "SEG_D"),
        ("row", "p4 D, p5 P6 → p6(t5)→p12", "t5"),
        ("row", "p9 P4, p10 P7 → p8(t6)→p13", "t6"),
        ("row", "p12 t5, p13 t6 → p11", "SEG_F"),
        ("sep", "", ""),
        ("note", "U7 — Segmento g (2 comp. libres):", ""),
        ("row", "p1 D, p2 X3 → p3(t7)→p4, p5 P3 → p6", "SEG_G"),
    ])

    # Col 5: Salida Display + Divisores + ESP32 + Aviso
    s.card(1670, 120, 220, 260, "Display 7-seg (CC)", COLOR["seg"], "#fff5fa", [
        ("note", "7 × R 330 Ω en serie:", ""),
        ("row", "SEG_A → pin 7", "seg a"),
        ("row", "SEG_B → pin 6", "seg b"),
        ("row", "SEG_C → pin 4", "seg c"),
        ("row", "SEG_D → pin 2", "seg d"),
        ("row", "SEG_E → pin 1", "seg e"),
        ("row", "SEG_F → pin 9", "seg f"),
        ("row", "SEG_G → pin 10", "seg g"),
        ("row", "p3, p8 → GND", "p5 (DP) libre"),
    ])

    s.card(1670, 410, 220, 180, "Divisores 5 V → 3.3 V", COLOR["tmp"], "#f8fafc", [
        ("note", "7 pares (1 kΩ + 2.2 kΩ):", ""),
        ("row", "SEG_X → 1 kΩ", "nodo 3.3 V"),
        ("row", "nodo → 2.2 kΩ", "GND"),
        ("row", "nodo → GPIO", "ESP32"),
        ("sep", "", ""),
        ("note", "Medir con multimetro (~2.4-3.4 V)", ""),
    ])

    s.card(1670, 620, 220, 250, "ESP32 DevKit", "#1e3a5f", "#f3f7fc", [
        ("row", "SEG_A / SEG_B", "GPIO 36 / 39"),
        ("row", "SEG_C / SEG_D", "GPIO 34 / 35"),
        ("row", "SEG_E / SEG_F", "GPIO 32 / 33"),
        ("row", "SEG_G", "GPIO 25"),
        ("sep", "", ""),
        ("row", "GND", "riel azul"),
        ("note", "Opcional DIP: 26, 27, 14, 13", ""),
    ])

    s.card(1260, 745, 340, 110, "ADVERTENCIA ELECTRICA", "#b91c1c", "#fef2f2", [
        ("warn", "NO conectar +5 V de la fuente a 3V3 ni VIN", ""),
        ("warn", "del ESP32 mientras este conectado por USB.", ""),
        ("note", "El unico enlace permitido es GND comun.", ""),
    ])

    # ------------------------------------------------------------------
    # Conexiones ortogonales verificadas (sin aristas faltantes)
    # ------------------------------------------------------------------
    # 1. Alimentacion (+5V y GND) desde Fuente hacia DIP y bus superior a todas las etapas
    s.poly([(185, 355), (185, 440)], stroke=COLOR["power"], sw=2.2)
    s.arrow_down(185, 440, COLOR["power"])
    s.pill(185, 398, "+5 V / GND", COLOR["power"], size=9)

    # Riel superior de alimentacion (+5V / GND) hacia Etapas 1, 3, 4 y Display
    s.poly([(330, 145), (360, 145), (360, 95), (1780, 95), (1780, 120)], stroke=COLOR["power"], sw=1.8, dash="6,4")
    for tx in (590, 1005, 1430):
        s.line(tx, 95, tx, 130 if tx != 1005 else 175, COLOR["power"], 1.8, dash="6,4")
        s.jdot(tx, 95, COLOR["power"], 3.5)
        s.arrow_down(tx, 130 if tx != 1005 else 175, COLOR["power"], 5)
    s.arrow_down(1780, 120, COLOR["power"], 5)
    s.pill(1005, 95, "+5 V / GND (p14, p7, cap 0.1 µF y Display GND)", COLOR["power"], size=9)

    # GND comun obligatorio hacia ESP32 (sale por la izquierda de Fuente y va por abajo)
    s.poly([(40, 200), (20, 200), (20, 905), (1780, 905), (1780, 870)],
           stroke=COLOR["gnd"], sw=2.0, dash="5,3")
    s.arrow_up(1780, 870, COLOR["gnd"], 5)
    s.pill(940, 905, "GND comun obligatorio (riel azul → pin GND del ESP32)", COLOR["gnd"], size=9.5)

    # 2. Bus BCD (D, C, B, A) desde DIP hacia Etapas 1, 2, 3 y 4
    #    Sale por la derecha del DIP hacia el tronco BCD en x = 380 y baja a un bus inferior en y = 735
    s.line(330, 545, 380, 545, COLOR["bcd"], 2.4)
    s.jdot(380, 545, COLOR["bcd"])
    # Hacia U1 (C, B, A)
    s.poly([(380, 545), (380, 270), (430, 270)], stroke=COLOR["bcd"], sw=2.2)
    s.arrow_right(430, 270, COLOR["bcd"])
    s.pill(380, 350, "C, B, A", COLOR["bcd"], size=9)
    # Hacia U8 (C, B, A)
    s.poly([(380, 545), (380, 590), (430, 590)], stroke=COLOR["bcd"], sw=2.2)
    s.arrow_right(430, 590, COLOR["bcd"])
    s.pill(405, 610, "C, B, A", COLOR["bcd"], size=9)
    # Bus inferior BCD hacia U2/U3 y U4..U7 (D, C, B, A)
    s.poly([(380, 545), (380, 735), (1215, 735), (1215, 625), (1260, 625)], stroke=COLOR["bcd"], sw=2.2)
    s.arrow_right(1260, 625, COLOR["bcd"])
    s.pill(1215, 675, "D, C, B, A", COLOR["bcd"], size=9)
    # Derivacion hacia U2/U3 (A, B, C)
    s.poly([(805, 735), (805, 570), (850, 570)], stroke=COLOR["bcd"], sw=2.2)
    s.line(805, 570, 805, 340, COLOR["bcd"], 2.2)
    s.line(805, 340, 850, 340, COLOR["bcd"], 2.2)
    s.jdot(805, 735, COLOR["bcd"])
    s.jdot(805, 570, COLOR["bcd"])
    s.arrow_right(850, 340, COLOR["bcd"])
    s.arrow_right(850, 570, COLOR["bcd"])
    s.pill(795, 665, "C, B, A", COLOR["bcd"], size=9)

    # 3. U8 <-> U1: XOR crudo (C⊕A, B⊕A) sube a U1 para generar X1, X2
    s.line(590, 480, 590, 405, COLOR["xor"], 2.4)
    s.arrow_up(590, 405, COLOR["xor"])
    s.pill(590, 442, "C⊕A (p3), B⊕A (p6) → X1, X2", COLOR["xor"], size=9)

    # 4. Salidas de U1:
    #    (a) ~C, ~B, ~A -> Etapa 3 (U2 y U3)
    s.line(750, 240, 795, 240, COLOR["inv"], 2.3)
    s.jdot(795, 240, COLOR["inv"])
    s.line(795, 240, 850, 240, COLOR["inv"], 2.3)
    s.arrow_right(850, 240, COLOR["inv"])
    s.poly([(795, 240), (795, 515), (850, 515)], stroke=COLOR["inv"], sw=2.3)
    s.arrow_right(850, 515, COLOR["inv"])
    s.pill(800, 212, "~C, ~B, ~A", COLOR["inv"], size=9)

    #    (b) ~C, ~B, X1, X2 -> Etapa 4 (U4) [ANTES FALTABA ESTA CONEXION!]
    s.poly([(750, 160), (1185, 160), (1185, 195), (1260, 195)], stroke=COLOR["inv"], sw=2.3)
    s.arrow_right(1260, 195, COLOR["inv"])
    s.pill(985, 150, "~C, ~B, X1, X2 (desde U1 hacia U4)", COLOR["inv"], size=9.2)

    # 5. Salida de U8: X3 = C⊕B -> Etapa 4 (U7 p2)
    s.poly([(750, 660), (775, 660), (775, 705), (1235, 705), (1235, 655), (1260, 655)],
           stroke=COLOR["xor"], sw=2.2)
    s.arrow_right(1260, 655, COLOR["xor"])
    s.pill(1005, 705, "X3 = C ⊕ B (desde U8 p8 hacia U7 p2)", COLOR["xor"], size=9)

    # 6. U2 -> U3 (P4 = C·~B)
    s.line(1005, 410, 1005, 455, COLOR["and"], 2.2)
    s.arrow_down(1005, 455, COLOR["and"])
    s.pill(1005, 432, "P4", COLOR["and"], size=9)

    # 7. Productos AND (P1..P7) desde U2 y U3 -> Etapa 4 (U5, U6, U7)
    s.line(1160, 290, 1205, 290, COLOR["and"], 2.4)
    s.line(1160, 550, 1205, 550, COLOR["and"], 2.4)
    s.line(1205, 290, 1205, 550, COLOR["and"], 2.4)
    s.jdot(1205, 420, COLOR["and"])
    s.line(1205, 420, 1260, 420, COLOR["and"], 2.4)
    s.arrow_right(1260, 420, COLOR["and"])
    s.pill(1205, 365, "P1..P7", COLOR["and"], size=9.2)

    # 8. Salidas finales SEG_A..SEG_G -> Display (330 Ohm) y Divisores -> ESP32
    s.line(1600, 390, 1635, 390, COLOR["seg"], 2.6)
    s.jdot(1635, 390, COLOR["seg"])
    s.poly([(1635, 390), (1635, 250), (1670, 250)], stroke=COLOR["seg"], sw=2.4)
    s.arrow_right(1670, 250, COLOR["seg"])
    s.poly([(1635, 390), (1635, 500), (1670, 500)], stroke=COLOR["seg"], sw=2.4)
    s.arrow_right(1670, 500, COLOR["seg"])
    s.pill(1635, 330, "SEG_A..G", COLOR["seg"], size=9)

    # Divisores -> ESP32
    s.line(1780, 590, 1780, 620, COLOR["seg"], 2.4)
    s.arrow_down(1780, 620, COLOR["seg"])
    s.pill(1780, 605, "3.3 V", COLOR["seg"], size=8.5)

    # Nota de verificacion y leyenda abajo
    s.rect(40, 945, W - 80, 110, fill="#ffffff", stroke="#cbd5e1", sw=1.2, rx=8, layer="cards")
    s.text(60, 972, "Resumen de verificacion funcional (verificar_decodificador.py):", 12, "#0f172a", anchor="start", weight="bold")
    s.text(60, 995,
           "0: abcdef   |   1: bc   |   2: abdeg   |   3: abcdg   |   4: bcfg   |   5: acdfg   |   6: acdefg   |   7: abc   |   8: abcdefg   |   9: abcdfg",
           11, "#334155", anchor="start")
    s.text(60, 1020,
           "Señales intermedias:   X1 = ¬(C⊕A)   ·   X2 = ¬(B⊕A)   ·   X3 = C⊕B   ·   P1=~C·~A   P2=~C·B   P3=B·~A   P4=C·~B   P5=C·~B·A   P6=~B·~A   P7=C·~A",
           10.5, "#475569", anchor="start")
    s.text(60, 1042,
           "Orden de armado recomendado:  1) Rieles +5V/GND + ESP32 GND   2) Energizar U1..U8 + cap 0.1 µF   3) DIP + NOT/XOR   4) AND   5) OR   6) Probar display (sin ESP32)   7) Divisores + ESP32",
           10.5, "#1e293b", anchor="start", weight="bold")

    return s


if __name__ == "__main__":
    out = Path(__file__).with_name("esquematico_conexiones.svg")
    build().save(out)
    print(f"Generado: {out}")
