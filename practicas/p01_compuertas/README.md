# Práctica 01 — Compuertas lógicas básicas

**Tema:** álgebra booleana · **Dificultad:** fácil

## Objetivo

Comprobar las siete compuertas fundamentales y su asignación concurrente en
VHDL (sin procesos).

| Entrada | Origen | Salida | Destino |
| --- | --- | --- | --- |
| `A` | `SW(0)` | `A AND B` | `LED(0)` |
| `B` | `SW(1)` | `A OR B` | `LED(1)` |
| | | `NOT A` | `LED(2)` |
| | | `A XOR B` | `LED(3)` |
| | | `A NAND B` | `LED(4)` |
| | | `A NOR B` | `LED(5)` |
| | | `A XNOR B` | `LED(6)` |

## Cómo simular

```bash
cd practicas/p01_compuertas
make sim
make wave
```

El testbench recorre las cuatro combinaciones de `A` y `B` y verifica las siete
salidas a la vez.

## Cómo probar en la placa

```bash
make bit && make program
```

Mueve `SW(0)` y `SW(1)` y compara los LEDs con la tabla de verdad.

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — álgebra booleana y compuertas.
- `docs/03_guia_lenguaje_vhdl.md` — asignaciones concurrentes.
