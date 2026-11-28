# Práctica 08 — Registro de desplazamiento y contador mod-N

**Tema:** circuitos secuenciales · **Dificultad:** media

## Objetivo

Integrar dos bloques secuenciales que comparten reloj, habilitación y reset: un
registro de desplazamiento y un contador modular. Es el paso previo natural a
las máquinas de estados de la práctica 09.

## Entradas y salidas

| Señal | Origen / destino | Uso |
| --- | --- | --- |
| `serial` | `SW(0)` | bit que entra por la derecha al registro |
| `carga` | `SW(1)` | 1 = cargar `A5`, 0 = desplazar |
| `RST` | `SW(15)` | reset a nivel alto |
| `registro` | `LED(7:0)` | contenido del registro |
| `cuenta` | `LED(11:8)` | cuenta de 0 a `MODULO-1` |

## Cómo simular

```bash
cd practicas/p08_registros_contadores
make sim
make sim SIM_ARGS="-gDIVISOR=5 -gMODULO=8"
make wave
```

El testbench espera a que las señales cambien en vez de contar ciclos, así que
sigue siendo válido aunque cambies los generics.

## Generics

- `DIVISOR`: ciclos entre eventos (50 000 000 → medio segundo en la placa).
- `MODULO`: el contador va de 0 a `MODULO-1` (por defecto 10).

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — registros de desplazamiento y contadores.
- `docs/03_guia_lenguaje_vhdl.md` — generics y procesos sincronos.
