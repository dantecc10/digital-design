# Práctica 03 — Sumador ripple-carry de 4 bits

**Tema:** circuitos aritméticos · **Dificultad:** media

## Objetivo

Construir un sumador de 4 bits a partir de cuatro sumadores completos de 1 bit.
El acarreo de cada etapa se conecta con la entrada de la siguiente (`generate`).

| Entrada | Origen | Salida | Destino |
| --- | --- | --- | --- |
| `A` | `SW(3:0)` | `S` (suma) | `LED(3:0)` |
| `B` | `SW(7:4)` | `Cout` (overflow) | `LED(4)` |
| `Cin` | `SW(8)` | | |

## Cómo simular

```bash
cd practicas/p03_sumador
make sim
make wave
```

El testbench prueba seis vectores, incluidos `15 + 15 + 1 = 31` (con
acarreo final) y `7 + 8 = 15`.

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — sumadores y restadores.
- `docs/03_guia_lenguaje_vhdl.md` — sentencia `generate`.
