# Práctica 02 — Formas canónicas y minimización

**Tema:** álgebra booleana · **Dificultad:** media

## Objetivo

Partir de la forma canónica de una función y obtener su expresión mínima con
un mapa de Karnaugh. La función es:

```
F(A,B,C) = Σm(1,2,3,7) = A'B'C + A'BC' + A'BC + ABC
F_min     = A'C + A'B + BC
```

| Entrada | Origen | Salida | Destino |
| --- | --- | --- | --- |
| `A`, `B`, `C` | `SW(2:0)` | forma canónica | `LED(0)` |
| | | forma minimizada | `LED(1)` |

Ambas salidas deben ser siempre iguales.

## Cómo simular

```bash
cd practicas/p02_formas_canonicas
make sim
make wave
```

El testbench recorre las ocho combinaciones posibles de `A`, `B` y `C`.

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — minitérminos, K-maps.
- `docs/03_guia_lenguaje_vhdl.md` — operadores lógicos.
