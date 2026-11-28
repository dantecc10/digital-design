# Práctica 05 — Decodificador 3 a 8

**Tema:** circuitos combinacionales · **Dificultad:** fácil

## Objetivo

Convertir un código de 3 bits en una salida *one-hot*: exactamente un LED
encendido, el que corresponde al valor de la entrada.

| Entrada | Origen | Salida | Destino |
| --- | --- | --- | --- |
| `SEL` | `SW(2:0)` | salida one-hot | `LED(7:0)` |

## Cómo simular

```bash
cd practicas/p05_decodificador
make sim
make wave
```

El testbench recorre las ocho entradas y verifica que solo se enciende el bit
correcto.

## Referencias

- `docs/01_teoria_diseno_digital_morris_mano.md` — decodificadores.
- `docs/03_guia_lenguaje_vhdl.md` — `with select`.
