# Práctica 04 — Comparador de 4 bits

**Tema:** circuitos aritméticos · **Dificultad:** fácil

## Objetivo

Diseñar un comparador de magnitud que indique si `A > B`, `A = B` o `A < B`.

| Entrada | Origen | Salida | Destino |
| --- | --- | --- | --- |
| `A` | `SW(3:0)` | `A > B` | `LED(0)` |
| `B` | `SW(7:4)` | `A = B` | `LED(1)` |
| | | `A < B` | `LED(2)` |

Solo una de las tres salidas puede estar a `1` a la vez.

## Cómo simular

```bash
cd practicas/p04_comparador
make sim
make wave
```

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — comparadores.
- `docs/03_guia_lenguaje_vhdl.md` — tipo `unsigned` y comparaciones.
