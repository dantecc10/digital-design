# Práctica 07 — Flip-flops D, JK y T

**Tema:** circuitos secuenciales · **Dificultad:** media

## Objetivo

Analizar los tres biestables básicos con un único banco compartido. El JK es el
que más conceptos reúne: mantener, poner a 1, poner a 0 y alternar.

## Entradas y salidas

| Señal | Origen / destino | Uso |
| --- | --- | --- |
| `D` | `SW(0)` | dato del flip-flop D |
| `J`, `K` | `SW(1)`, `SW(2)` | entradas del JK |
| `T` | `SW(3)` | entrada del T |
| `RST` | `SW(15)` | reset a nivel alto |
| `Q_D`, `Q_JK`, `Q_T` | `LED(0)`, `LED(1)`, `LED(2)` | estados |

Un divisor interno (`DIVISOR`, por defecto 50 000 000) genera la habilitación,
de modo que en la placa los LEDs cambian dos veces por segundo.

## Cómo simular

```bash
cd practicas/p07_flipflops
make sim
make sim SIM_ARGS="-gDIVISOR=5"   # otro divisor, sin tocar el código
make wave
```

El testbench espera a que cada salida cambie en vez de contar ciclos, así que
sigue funcionando aunque cambies `DIVISOR`.

## Tabla del JK

| J | K | Q siguiente |
|---|---|-------------|
| 0 | 0 | mantiene |
| 0 | 1 | 0 |
| 1 | 0 | 1 |
| 1 | 1 | ¬Q (alterna) |

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — latches y flip-flops.
- `docs/03_guia_lenguaje_vhdl.md` — procesos con `rising_edge`.
