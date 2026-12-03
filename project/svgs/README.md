# Piezas gráficas del mapa físico

Los iconos de los componentes del [`mapa_protoboard.svg`](../mapa_protoboard.svg)
son piezas reales de la librería **Fritzing**, no dibujos aproximados. Se
incrustan en el SVG generado como `data:image/svg+xml;base64,...`, de modo que
el archivo es autocontenido.

## Origen y licencia

| Archivo | Pieza original | Fuente | Licencia |
| --- | --- | --- | --- |
| `74LS04.svg` | 74LS04 (DIP-14) | [Adr-hyng/74LS-Series-Fritzing-Parts](https://github.com/Adr-hyng/74LS-Series-Fritzing-Parts) — `Breadboard/74LS04.svg` | CC BY-SA 3.0 |
| `74LS08.svg` | 74LS08 (DIP-14) | ídem — `Breadboard/74LS08.svg` | CC BY-SA 3.0 |
| `74LS32.svg` | 74LS32 (DIP-14) | ídem — `Breadboard/74LS32.svg` | CC BY-SA 3.0 |
| `74LS86.svg` | 74LS86 (DIP-14) | derivado de `74LS32.svg` (solo se cambia la serigrafía del chip) | CC BY-SA 3.0 |
| `display_7seg.svg` | Display de 7 segmentos | [fritzing/fritzing-parts](https://github.com/fritzing/fritzing-parts) — `svg/core/breadboard/7-segment display.svg` | CC BY-SA 3.0 |
| `resistor.svg` | Resistencia axial con bandas | ídem — `svg/core/breadboard/resistor_5bands.svg` | CC BY-SA 3.0 |
| `capacitor.svg` | Capacitor cerámico azul | ídem — `svg/core/breadboard/ceramic_capacitor_blue_leg.svg` | CC BY-SA 3.0 |
| `fuente.svg` | Fuente DC de laboratorio | ídem — `svg/core/breadboard/power_supply_dc_lab_1_breadboard.svg` | CC BY-SA 3.0 |

El DIP switch de 4 posiciones y la placa ESP32 del mapa se dibujan con SVG
propio del generador (no son piezas externas).

Las piezas se usan sin modificaciones salvo el reetiquetado del `74LS86` y el
escalado en el momento de incrustarlas. La atribución también aparece al pie
del `mapa_protoboard.svg` generado.

CC BY-SA 3.0: <https://creativecommons.org/licenses/by-sa/3.0/>
