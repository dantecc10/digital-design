# Guía de armado — Decodificador BCD → 7 segmentos (74LS) + ESP32

Guía **progresiva** para montar el circuito en protoboard. Está pensada para
seguirla con el móvil o impresa, paso a paso, sin tener que mirar el mapa
completo (que tiene todos los cables a la vez y abruma).

- Mapa físico completo: [`mapa_protoboard.svg`](./mapa_protoboard.svg) (| [`mapa_protoboard_original.svg`](./mapa_protoboard_original.svg) = versión de la compañera sin correcciones)
- Diagramas de este documento: [`pasos/`](./pasos/)
- Generador de los pasos: [`generar_pasos.py`](./generar_pasos.py) (`python3 project/generar_pasos.py`)
- Visor interactivo: pestaña **Montaje por pasos** en el front (`make web`).

### Imágenes de cada paso (rutas relativas)

| Paso | SVG (vectorial) | PNG (rápido) |
| --- | --- | --- |
| 1 · Colocar los componentes | [pasos/paso_1.svg](./pasos/paso_1.svg) | [pasos/paso_1.png](./pasos/paso_1.png) |
| 2 · Alimentación | [pasos/paso_2.svg](./pasos/paso_2.svg) | [pasos/paso_2.png](./pasos/paso_2.png) |
| 3 · Entradas BCD | [pasos/paso_3.svg](./pasos/paso_3.svg) | [pasos/paso_3.png](./pasos/paso_3.png) |
| 4 · Lógica intermedia | [pasos/paso_4.svg](./pasos/paso_4.svg) | [pasos/paso_4.png](./pasos/paso_4.png) |
| 5 · Etapa OR | [pasos/paso_5.svg](./pasos/paso_5.svg) | [pasos/paso_5.png](./pasos/paso_5.png) |
| 6 · Display | [pasos/paso_6.svg](./pasos/paso_6.svg) | [pasos/paso_6.png](./pasos/paso_6.png) |
| 7 · Divisores y ESP32 | [pasos/paso_7.svg](./pasos/paso_7.svg) | [pasos/paso_7.png](./pasos/paso_7.png) |

---

## Convención de símbolos (importante)

| Símbolo | Significado |
| --- | --- |
| <span style="color:#d62828">●</span> punto de color con borde blanco | **nodo = cables unidos** (misma red) |
| cruce de cables **sin punto** | **sin conexión**: un cable pasa por encima del otro |
| línea gris semitransparente | continuidad interna de la tira de 5 agujeros de la protoboard |
| cable de color | cable externo (el color indica la red, ver leyenda superior) |

> Si dos cables de **distinto color** se cruzan y **no** hay punto, **no** se
> conectan. Si hay punto, sí están unidos (y el color del punto indica la red
> resultante).

---

## Paso 1 de 7 — Colocar los componentes

Coloca todos los componentes **sin conectar cables**. Revisa la orientación.

- [ ] 8 integrados DIP-14 (muesca a la **izquierda**, pin 1 abajo-izquierda):
      U1 74LS04, U8 74LS86, U2/U3 74LS08, U4…U7 74LS32.
- [ ] DIP switch de 4 posiciones (D, C, B, A).
- [ ] Display de 7 segmentos de **cátodo común**.
- [ ] 8 condensadores cerámicos 104 (0.1 µF) de desacoplo.
- [ ] Resistencias: 330 Ω (×7), 10 kΩ (×4), 1 kΩ (×7) y 2.2 kΩ (×7).
- [ ] Fuente de 5 V y ESP32 DevKit (la ESP32 va **fuera** de la protoboard).

[![Paso 1](pasos/paso_1.svg)](pasos/paso_1.svg)

[Ver en detalle: SVG](./pasos/paso_1.svg) · [PNG](./pasos/paso_1.png)

---

## Paso 2 de 7 — Alimentación: +5 V y GND de los chips

**No insertes los chips con la alimentación ya conectada.** Primero arma los
rieles, luego inserta/energiza los chips.

- [ ] Puentes entre los rieles de las dos protoboards (rojo = +5 V, azul = GND).
- [ ] Fuente de 5 V a los rieles: rojo → +5 V, azul → GND.
- [ ] **p14** de cada chip a +5 V y **p7** a GND.
- [ ] Condensador 104 entre p14 y p7 de **cada** chip (lo más cerca posible).

[![Paso 2](pasos/paso_2.svg)](pasos/paso_2.svg)

[Ver en detalle: SVG](./pasos/paso_2.svg) · [PNG](./pasos/paso_2.png)

---

## Paso 3 de 7 — Entradas BCD desde el DIP switch

- [ ] Pines 1-4 del DIP a +5 V.
- [ ] Pines 5-8 del DIP a una resistencia de 10 kΩ y de ahí a GND (pull-down).
- [ ] Buses **D, C, B y A** desde el DIP hasta los pines de los chips.

[![Paso 3](pasos/paso_3.svg)](pasos/paso_3.svg)

[Ver en detalle: SVG](./pasos/paso_3.svg) · [PNG](./pasos/paso_3.png)

---

## Paso 4 de 7 — Lógica intermedia: NOT, XOR y AND

- [ ] Puentes U8 p3 → U1 p9 (`X1r`) y U8 p6 → U1 p11 (`X2r`).
- [ ] Negaciones `~C`, `~B` y `~A` desde U1.
- [ ] XOR/XNOR `X1`, `X2` y `X3`.
- [ ] Productos `P1`…`P7` (U2 y U3).

[![Paso 4](pasos/paso_4.svg)](pasos/paso_4.svg)

[Ver en detalle: SVG](./pasos/paso_4.svg) · [PNG](./pasos/paso_4.png)

---

## Paso 5 de 7 — Etapa OR (U4 a U7)

- [ ] Puentes internos `t1` (U4), `t6` (U6) y `t7` (U7).
- [ ] Puente `t5` (U6) y el de `SEG_E` (U5).
- [ ] Puentes entre chips `t2` (U4→U5), `t3` y `t4` (U5→U6).

[![Paso 5](pasos/paso_5.svg)](pasos/paso_5.svg)

[Ver en detalle: SVG](./pasos/paso_5.svg) · [PNG](./pasos/paso_5.png)

---

## Paso 6 de 7 — Display de 7 segmentos

El display se inserta en las **columnas 51-55**, con los pines **10, 9, 8, 7, 6
arriba** (fila e) y **1, 2, 3, 4, 5 abajo** (fila f). Las patitas grises del
diagrama unen el cuerpo con cada agujero.

- [ ] Bus de segmentos desde la salida de U4…U7.
- [ ] Resistencia de **330 Ω** en serie con cada segmento.
- [ ] Conexión a los pines del display según la tabla:

| Segmento | Pin del display | Origen |
| --- | --- | --- |
| a | 7 | `SEG_A` (U4 p6) |
| b | 6 | `SEG_B` (U4 p8) |
| c | 4 | `SEG_C` (U5 p3) |
| d | 2 | `SEG_D` (U6 p3) |
| e | 1 | `SEG_E` (U5 p6) |
| f | 9 | `SEG_F` (U6 p11) |
| g | 10 | `SEG_G` (U7 p6) |
| común | 3 y 8 | GND (directo, sin resistencia) |
| DP | 5 | libre |

[![Paso 6](pasos/paso_6.svg)](pasos/paso_6.svg)

[Ver en detalle: SVG](./pasos/paso_6.svg) · [PNG](./pasos/paso_6.png)

---

## Paso 7 de 7 — Divisores de voltaje y ESP32

Cada segmento se atenúa de 5 V a 3.3 V antes de entrar al ESP32:

```
[SEG_X] ---[ R 1 kΩ ]--- NODO ---[ R 2.2 kΩ ]--- GND
                            |
                            +---- cable al GPIO del ESP32
```

| Señal | GPIO ESP32 |
| --- | --- |
| `SEG_A` | 36 (VP) |
| `SEG_B` | 39 (VN) |
| `SEG_C` | 34 |
| `SEG_D` | 35 |
| `SEG_E` | 32 |
| `SEG_F` | 33 |
| `SEG_G` | 25 |

- [ ] 7 divisores 1 kΩ / 2.2 kΩ.
- [ ] Nodo de 3.3 V a los GPIOs de la tabla.
- [ ] **GND del riel azul a un GND del ESP32** (tierra común obligatoria).

[![Paso 7](pasos/paso_7.svg)](pasos/paso_7.svg)

[Ver en detalle: SVG](./pasos/paso_7.svg) · [PNG](./pasos/paso_7.png)

> **Opcional:** para leer también el DIP, añade 4 divisores iguales y
> conecta D→26, C→27, B→14, A→13.

---

## Verificación antes de conectar la ESP32

1. Fuente a 5 V y **ESP32 desconectado** (solo compuerta de la fuente).
2. Mueve el DIP de `0000` a `1001` y comprueba que el display muestra **0…9**.
3. Si algún segmento no enciende o queda fijo, revisa el display (cátodo común)
   y las 7 resistencias de 330 Ω.

| Dígito | DIP (D C B A) | Segmentos |
| --- | --- | --- |
| 0 | 0 0 0 0 | `abcdef` |
| 1 | 0 0 0 1 | `bc` |
| 2 | 0 0 1 0 | `abdeg` |
| 3 | 0 0 1 1 | `abcdg` |
| 4 | 0 1 0 0 | `bcfg` |
| 5 | 0 1 0 1 | `acdfg` |
| 6 | 0 1 1 0 | `acdefg` |
| 7 | 0 1 1 1 | `abc` |
| 8 | 1 0 0 0 | `abcdefg` |
| 9 | 1 0 0 1 | `abcdfg` |

---

## Advertencias eléctricas

- **Nunca** conectes el +5 V de la fuente a los pines **3V3** ni **VIN** del
  ESP32 mientras esté conectado por USB. El único enlace entre ambos sistemas es
  **GND**.
- Inserta los integrados **después** de preparar los rieles.
- GPIO 34, 35, 36 y 39 del ESP32 son **solo entrada**.
- Mide el nodo del divisor con el multímetro: con 5 V debería quedar ≈3.44 V
  (sobre el límite de 3.3 V); la salida típica de un 74LS (~3.5 V) lo deja
  ≈2.4 V. Si hace falta, sube la resistencia inferior a 2.4 kΩ.

---

## Referencias

- Netlist pin a pin: [`esquematico_conexiones.md`](./esquematico_conexiones.md)
- Estado del proyecto y firmware: [`docs/08_proyecto_decodificador_bcd_7_segmentos.md`](../docs/08_proyecto_decodificador_bcd_7_segmentos.md)
- Firmware ESP32: [`esp32/`](./esp32/README.md)
- Verificador de la tabla de verdad: [`verificar_decodificador.py`](./verificar_decodificador.py)
