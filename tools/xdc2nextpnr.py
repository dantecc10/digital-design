#!/usr/bin/env python3
"""Convierte un XDC de Vivado al dialecto que entiende nextpnr-xilinx.

Por que hace falta
-----------------
Vivado y nextpnr-xilinx NO leen el mismo formato de restricciones, aunque ambos
llamen "XDC" al fichero. nextpnr implementa un subconjunto de UG835 escrito a
mano (himbaechel/uarch/xilinx/xdc.cc) y tiene dos limitaciones que hacen fallar,
o fallar en silencio, un XDC de Digilent tal cual:

  1. El punto y coma final de cada linea de Vivado se tokeniza como un
     argumento mas y el parser aborta con
         error: failed to parse target (on line N)
     Es un ERROR DURO: no se genera bitstream.

  2. Los espacios dentro de las llaves del selector, p.ej.
         [get_ports { SW[0] }]
     hacen que el nombre del puerto se lea como "{" y no se encuentre nada.
     No hay error: la restriccion se IGNORA EN SILENCIO, nextpnr coloca el pin
     donde le parece y el bitstream sale mal. Es el fallo peligroso.

Este script deja el XDC en el subconjunto que nextpnr si acepta:

    set_property -dict { PACKAGE_PIN E3 IOSTANDARD LVCMOS33 } [get_ports {clk}]
    create_clock -period 10.00 [get_ports {clk}]

Notas del parser verificadas en el codigo (no de la documentacion):

  * `-dict { ... }` si se soporta, y `PACKAGE_PIN` se traduce a `LOC`.
  * Tambien vale la forma de dos lineas `set_property LOC <pin> [get_ports <p>]`.
  * `-add`, `-name` y `-waveform` de create_clock se aceptan pero se ignoran
    (con aviso), asi que aqui se eliminan para no ensuciar la salida.
  * Un selector `get_ports {X}` que no exista en el diseño NO es un error: se
    ignora en silencio. Por eso se puede emitir el XDC completo de la placa
    (todas las señales) y cada practica usara solo las suyas.
  * En cambio, un puerto del diseño SIN restringir en el XDC si es un error
    ("unconstrained IO not supported"), asi que los nombres importan.
  * Los indices de bus van con corchetes dentro de las llaves: {LED[0]}.

Uso
---
    # XDC completo de la placa, todas las señales activas
    python3 tools/xdc2nextpnr.py constraints/Nexys-4-DDR-Master.vivado.xdc \\
        -o constraints/nexys4ddr-master.xdc

    # solo algunos grupos, para un XDC corto y legible
    python3 tools/xdc2nextpnr.py entrada.xdc --group clock --group leds

    # ver que grupos y que nombres de puerto hay disponibles
    python3 tools/xdc2nextpnr.py entrada.xdc --list
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# "##Buttons" o "# 7 segment display" -> nombre de grupo en minusculas sin
# espacios: "buttons", "7segmentdisplay".
SECTION_RE = re.compile(r"^#+\s*(.*?)\s*$")

# set_property -dict { PACKAGE_PIN E3 IOSTANDARD LVCMOS33 } [get_ports { CLK100MHZ }];
DICT_RE = re.compile(
    r"^set_property\s+-dict\s*\{(?P<dict>[^}]*)\}\s*"
    r"\[(?P<sel>get_ports|get_cells|get_nets)\s*\{(?P<port>[^}]*)\}\]\s*;?\s*$"
)
# create_clock -add -name sys_clk_pin -period 10.00 -waveform {0 5} [get_ports {CLK100MHZ}];
CLOCK_RE = re.compile(
    r"^create_clock\b(?P<opts>.*?)\[get_ports\s*\{(?P<port>[^}]*)\}\]\s*;?\s*$"
)
PERIOD_RE = re.compile(r"-period\s+(?P<period>[0-9.]+)")

# El XDC de Digilent declara los segmentos del 7-segmentos y los botones como
# senales sueltas (CA, CB, ... / BTNC, BTNU, ...) porque sus ejemplos de
# Vivado los usan asi. En VHDL es mucho mas comodo un bus, asi que se
# renombran a la forma vectorial que usara la entidad. El pin fisico de cada
# senal no cambia: solo como se llama el puerto. El orden de los segmentos es
# el habitual a..g, y el de los botones es centro, arriba, izquierda, derecha,
# abajo.
RENAMES = {
    "CA": "CA[0]",
    "CB": "CA[1]",
    "CC": "CA[2]",
    "CD": "CA[3]",
    "CE": "CA[4]",
    "CF": "CA[5]",
    "CG": "CA[6]",
    "BTNC": "BTN[0]",
    "BTNU": "BTN[1]",
    "BTNL": "BTN[2]",
    "BTNR": "BTN[3]",
    "BTND": "BTN[4]",
}


def slug(text: str) -> str:
    """'7 segment display' -> '7segmentdisplay' (minusculas, sin espacios)."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


class Conversion:
    def __init__(self) -> None:
        self.group = "sin_grupo"
        self.lines: list[str] = []
        self.groups: list[tuple[str, str]] = []
        self.signals: dict[str, list[str]] = {}
        self.skipped: list[tuple[int, str, str]] = []
        self.current_key: str | None = None

    # -- emitimos ---------------------------------------------------------
    def emit(self, line: str) -> None:
        self.lines.append(line)

    def set_group(self, name: str) -> None:
        self.group = slug(name)
        if not self.groups or self.groups[-1][1] != self.group:
            self.groups.append((name, self.group))

    def record(self, port: str) -> None:
        self.signals.setdefault(self.group, [])
        if port not in self.signals[self.group]:
            self.signals[self.group].append(port)


def normalise_selector(port: str) -> str:
    """Quita los espacios que rompen el parser y conserva los [i] de los buses."""
    port = re.sub(r"\s+", "", port)
    return RENAMES.get(port, port)


def convert(src: Path, out: Path, wanted: set[str] | None, list_only: bool) -> int:
    conv = Conversion()
    kept_groups: set[str] = set()

    for raw in src.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue

        # Cabecera de seccion: "##Buttons", "##7 segment display"
        if line.startswith("#") and not line.lstrip("#").startswith(("set_property", "create_clock")):
            title = SECTION_RE.match(line).group(1)
            if title and not title.lower().startswith(
                ("this file", "to use", "uncomment", "rename")
            ):
                conv.set_group(title)
                continue

        # Digilent entrega todo comentado; quitamos el '#' inicial
        if line.startswith("#"):
            candidate = line.lstrip("#").strip()
            if not (candidate.startswith("set_property") or candidate.startswith("create_clock")):
                continue
            line = candidate

        # Digilent anade un comentario con el SITE del pin al final de cada
        # linea ("; #IO_L12P_T1_MRCC_35 Sch=clk100mhz"). nextpnr recorta la
        # linea en el primer '#' (ver xdc.cc), asi que se hace igual aqui.
        line = line.split("#", 1)[0].strip()
        if not line:
            continue

        m = DICT_RE.match(line)
        if m:
            pairs = m.group("dict").split()
            if len(pairs) % 2:
                conv.skipped.append((0, line, "numero impar de propiedades en -dict"))
                continue
            props = dict(zip(pairs[0::2], pairs[1::2]))
            pin = props.get("PACKAGE_PIN") or props.get("LOC")
            if not pin:
                conv.skipped.append((0, line, "sin PACKAGE_PIN ni LOC"))
                continue
            port = normalise_selector(m.group("port"))
            if wanted is not None and conv.group not in wanted:
                continue
            kept_groups.add(conv.group)
            conv.record(port)
            dict_txt = " ".join(f"{k} {v}" for k, v in props.items())
            conv.emit(
                f"set_property -dict {{ {dict_txt} }} [{m.group('sel')} {{{port}}}]"
            )
            continue

        m = CLOCK_RE.match(line)
        if m:
            period = PERIOD_RE.search(m.group("opts"))
            if not period:
                conv.skipped.append((0, line, "create_clock sin -period"))
                continue
            port = normalise_selector(m.group("port"))
            if wanted is not None and conv.group not in wanted:
                continue
            kept_groups.add(conv.group)
            conv.record(port)
            # -add/-name/-waveform los acepta el parser pero los ignera con
            # aviso; se quitan para dejar la salida limpia.
            conv.emit(f"create_clock -period {period.group('period')} [get_ports {{{port}}}]")
            continue

        conv.skipped.append((0, line, "sin coincidencia con el subconjunto soportado"))

    if list_only:
        print(f"{src}: {sum(len(v) for v in conv.signals.values())} señales\n")
        for title, group in conv.groups:
            sigs = conv.signals.get(group, [])
            if not sigs:
                continue
            print(f"  {title}  (--group {group})")
            print(f"      {', '.join(sigs)}\n")
        if conv.skipped:
            print(f"  {len(conv.skipped)} linea(s) sin convertir:")
            for _, text, why in conv.skipped:
                print(f"      {why}: {text}")
        return 0

    if wanted is not None:
        faltan = wanted - kept_groups
        if faltan:
            print(
                f"error: grupos no encontrados: {', '.join(sorted(faltan))}\n"
                f"grupos disponibles: {', '.join(g for _, g in conv.groups)}",
                file=sys.stderr,
            )
            return 2

    header = [
        "# " + "-" * 70,
        f"# {out.name}",
        "#",
        "# Nexys 4 DDR Rev. C - restricciones de pines para el toolchain libre",
        "# (GHDL/Yosys + nextpnr-xilinx + Project X-Ray).",
        "#",
        "# GENERADO por tools/xdc2nextpnr.py desde el XDC maestro de Digilent.",
        "# No editar a mano: regenerar con",
        "#   python3 tools/xdc2nextpnr.py \\",
        "#       constraints/Nexys-4-DDR-Master.vivado.xdc \\",
        "#       -o constraints/nexys4ddr-master.xdc",
        "#",
        "# Contiene TODAS las senales de la placa. nextpnr ignora en silencio las",
        "# que no existan en tu diseno, asi que este mismo archivo sirve para",
        "# todas las practicas sin editarlo.",
        "#",
        "# IMPORTANTE: el nombre del puerto en tu entidad VHDL debe coincidir",
        "# exactamente con el de aqui (incluidas mayusculas y acentos: no los",
        "# pongas). Si un puerto no encuentra su pin, nextpnr aborta con",
        "#   unconstrained IO not supported",
        "# que significa: nombre o ancho de puerto incorrecto.",
        "#",
        "# Este archivo es especifico de nextpnr-xilinx. Para Vivado hay que usar",
        "# el original constraints/Nexys-4-DDR-Master.vivado.xdc, que viene",
        "# (comentado, hay que descomentar lo que uses).",
        "# " + "-" * 70,
        "",
    ]

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(header + conv.lines) + "\n", encoding="utf-8")

    total = sum(len(v) for v in conv.signals.values())
    print(f"{out}: {total} senales en {len(kept_groups)} grupo(s)")
    if conv.skipped:
        print(f"  aviso: {len(conv.skipped)} linea(s) del original no se convirtieron:")
        for _, text, why in conv.skipped[:10]:
            print(f"    - {why}: {text[:70]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Convierte un XDC de Vivado al dialecto de nextpnr-xilinx.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("Uso\n---")[-1],
    )
    ap.add_argument("entrada", type=Path, help="XDC de Vivado (el maestro de Digilent)")
    ap.add_argument("-o", "--salida", type=Path, help="XDC de salida para nextpnr")
    ap.add_argument(
        "--group",
        action="append",
        default=[],
        metavar="NOMBRE",
        help="emitir solo este grupo (repetible); ver --list",
    )
    ap.add_argument("--list", action="store_true", help="listar grupos y senales, no escribir")
    args = ap.parse_args()

    if not args.entrada.is_file():
        print(f"error: no existe {args.entrada}", file=sys.stderr)
        return 2
    if not args.list and not args.salida:
        ap.error("hace falta -o/--salida (o usa --list)")

    return convert(
        args.entrada, args.salida or Path("/dev/null"), set(args.group) or None, args.list
    )


if __name__ == "__main__":
    raise SystemExit(main())
