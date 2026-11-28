# Práctica 06 — Multiplexor 4:1

**Tema:** circuitos combinacionales · **Dificultad:** fácil

## Objetivo

Diseñar un multiplexor que elija una de cuatro entradas de 3 bits. Es el bloque
combinacional por excelencia: aparece en el examen de circuitos combinacionales
y se usa después dentro de la ALU y del multiplexor de display.

## Entradas y salidas (Nexys 4 DDR)

| Señal | Bits | Origen / destino | Uso |
| --- | --- | --- | --- |
| `SEL` | `SW(1:0)` | switches | selección |
| `D0` | `SW(4:2)` | switches | dato 0 |
| `D1` | `SW(7:5)` | switches | dato 1 |
| `D2` | `SW(10:8)` | switches | dato 2 |
| `D3` | `SW(13:11)` | switches | dato 3 |
| `Y` | `LED(2:0)` | LEDs | salida elegida |

SW(15:14) y LED(15:3) no se usan.

## Cómo simular

```bash
cd practicas/p06_multiplexor
make sim          # ejecuta mux4_1_tb.vhd
make wave         # abre GTKWave con la onda
```

El testbench comprueba las cuatro selecciones, que cambiar un dato no
seleccionado no afecte a la salida y que los LEDs sin uso queden a cero.

## Cómo probar en la placa

```bash
make bit && make program
```

Mueve `SW(1:0)` para elegir y `SW(13:2)` para cambiar los cuatro datos.

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — multiplexores.
- `docs/03_guia_lenguaje_vhdl.md` — asignaciones concurrentes `with select`.
