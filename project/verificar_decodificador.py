#!/usr/bin/env python3
"""
Verificador funcional del decodificador BCD -> 7 segmentos (74LS) + ESP32.

Reproduce exactamente el cableado descrito en project/context2.txt y comprueba
que los 10 digitos decimales (0000 ... 1001) encienden los segmentos correctos
del display de 7 segmentos (catodo comun).

Uso:
    python3 project/verificar_decodificador.py

Salida: 0 si todo coincide, 1 si hay alguna discrepancia.
"""

import sys

# Segmentos encendidos para cada digito decimal (catodo comun).
ESPERADO = {
    0: "abcdef",
    1: "bc",
    2: "abdeg",
    3: "abcdg",
    4: "bcfg",
    5: "acdfg",
    6: "acdefg",
    7: "abc",
    8: "abcdefg",
    9: "abcdfg",
}

ORDEN = "abcdefg"


def decodifica(d: int, c: int, b: int, a: int) -> dict:
    """Replica el cableado del guia: U8 (XOR), U1 (NOT), U2/U3 (AND), U4..U7 (OR)."""
    nc, nb, na = 1 - c, 1 - b, 1 - a

    # U8 - 74LS86 (XOR) + U1 - 74LS04 (XNOR)
    x1 = 1 - (c ^ a)   # U8 p3 -> U1 p9 -> p8
    x2 = 1 - (b ^ a)   # U8 p6 -> U1 p11 -> p10
    x3 = c ^ b         # U8 p8

    # U2 / U3 - 74LS08 (AND)
    p1 = nc & na       # U2 p3
    p2 = nc & b        # U2 p6
    p3 = b & na        # U2 p8
    p4 = c & nb        # U2 p11
    p5 = p4 & a        # U3 p3
    p6 = nb & na       # U3 p6
    p7 = c & na        # U3 p8

    # U4..U7 - 74LS32 (OR)
    seg_a = (d | b) | x1                                   # U4 p6
    seg_b = nc | x2                                       # U4 p8
    seg_c = (c | nb) | a                                  # U5 p3
    seg_e = p1 | p3                                       # U5 p6
    seg_d = d | seg_e | p2 | p5                           # U6 p3
    seg_f = (d | p6) | (p4 | p7)                          # U6 p11
    seg_g = (d | x3) | p3                                 # U7 p6

    return {
        "a": seg_a, "b": seg_b, "c": seg_c, "d": seg_d,
        "e": seg_e, "f": seg_f, "g": seg_g,
    }


def main() -> int:
    print("Digito | DIP (D C B A) | Encendido | Esperado | Resultado")
    print("-" * 68)
    fallos = 0
    for digito in range(10):
        d = (digito >> 3) & 1
        c = (digito >> 2) & 1
        b = (digito >> 1) & 1
        a = digito & 1
        seg = decodifica(d, c, b, a)
        encendido = "".join(s for s in ORDEN if seg[s])
        esperado = ESPERADO[digito]
        ok = encendido == esperado
        fallos += not ok
        print(f"  {digito}   |    {d}  {c}  {b}  {a}    | {encendido or '-':9s} | "
              f"{esperado:9s} | {'OK' if ok else 'FALLA'}")
    print("-" * 68)
    if fallos:
        print(f"ERROR: {fallos} digito(s) con segmentos incorrectos")
        return 1
    print("OK: los 10 digitos se decodifican correctamente")
    return 0


if __name__ == "__main__":
    sys.exit(main())
