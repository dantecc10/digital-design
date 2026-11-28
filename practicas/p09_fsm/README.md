# Práctica 09 — Detector de secuencia 1011 (Moore vs Mealy)

**Tema:** máquinas de estados finitas · **Dificultad:** difícil

## Objetivo

Diseñar el mismo detector con dos metodologías distintas y observar la
diferencia fundamental: **cuándo** se activa la salida.

| Máquina | Estados | La salida se activa… |
| --- | --- | --- |
| Moore | S0–S4 | un ciclo **después** del último bit (depende solo del estado) |
| Mealy | Q0–Q3 | en el **mismo ciclo** del último bit (depende del estado y de la entrada) |

La secuencia detectada es `1011`, **no solapada** (tras detectar se vuelve al
estado inicial).

## Entradas y salidas

| Señal | Origen / destino | Uso |
| --- | --- | --- |
| `bit` | `SW(0)` | bit serial entrante |
| `RST` | `SW(15)` | reset |
| `detectado_moore` | `LED(0)` | salida de la máquina Moore |
| `detectado_mealy` | `LED(1)` | salida de la máquina Mealy |
| `estado_moore` | `LED(5:2)` | codificación del estado Moore |
| `estado_mealy` | `LED(9:6)` | codificación del estado Mealy |
| `habilitación` | `LED(10)` | pulso del divisor (depuración) |

## Cómo simular

```bash
cd practicas/p09_fsm
make sim
make sim SIM_ARGS="-gDIVISOR=5"
make wave
```

El banco de pruebas envía `00101101011`, que contiene dos `1011`, y comprueba
que ambas máquinas detectan exactamente dos veces.

## Cómo probar en la placa

```bash
make bit && make program
```

El reloj muestrea un bit cada 0,5 s. Mueve `SW(0)` para formar `1-0-1-1` y
observa cómo `LED(1)` se enciende antes que `LED(0)`.

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — análisis y diseño de FSM, metodología ASM.
- `docs/03_guia_lenguaje_vhdl.md` — procesos con `case` y `rising_edge`.
