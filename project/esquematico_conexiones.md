# Esquemático de conexiones — Decodificador BCD → 7 segmentos (74LS) + ESP32

Documento derivado de [`project/context2.txt`](./context2.txt) (guía completa de
cableado). Reúne el diagrama del esquemático, el detalle **pin a pin** de cada
integrado, la tabla del display, los divisores de voltaje hacia el ESP32 y una
verificación funcional de los 10 dígitos.

Artefactos generados:

| Archivo | Descripción |
| --- | --- |
| [`esquematico_conexiones.svg`](./esquematico_conexiones.svg) | Esquemático vectorial por etapas (imprimible, escala sin pérdida) |
| [`esquematico_conexiones.png`](./esquematico_conexiones.png) | Esquemático rasterizado (vista rápida) |
| [`generar_esquematico.py`](./generar_esquematico.py) | Generador del esquemático lógico por etapas (Python stdlib) |
| [`esquematico_conexiones.dot`](./esquematico_conexiones.dot) | Fuente Graphviz alternativa |
| [`mapa_protoboard.svg`](./mapa_protoboard.svg) | **Mapa físico** tipo Tinkercad: dos protoboards con los componentes dibujados y cables por red |
| [`mapa_protoboard.png`](./mapa_protoboard.png) | Mapa físico rasterizado |
| [`mapa_protoboard_original.svg`](./mapa_protoboard_original.svg) / `.png` | Copia tal cual del mapa original de la compañera (sin correcciones) |
| [`generar_mapa_protoboard.py`](./generar_mapa_protoboard.py) | Generador del mapa físico (Python; incrusta piezas SVG reales) |
| [`svgs/`](./svgs/README.md) | Piezas Fritzing usadas como iconos (CC BY-SA 3.0, con atribución) |
| [`verificar_decodificador.py`](./verificar_decodificador.py) | Simulador del cableado (tabla de verdad) |
| [`esp32/`](./esp32/README.md) | Firmware Arduino de la ESP32 + configuración de ejemplo |

---

## 1. Esquemático general

![Esquemático de conexiones BCD a 7 segmentos con ESP32](./esquematico_conexiones.png)

```mermaid
flowchart TB
    F["Fuente 5 V<br/>riel rojo = +5 V, riel azul = GND<br/>p14 = +5 V, p7 = GND, cap 0.1 uF (104)"]
    DIP["DIP switch 4 posiciones<br/>SW1=D SW2=C SW3=B SW4=A<br/>pines 1,2,3,4 a +5 V, pull-down 10 k"]
    E1["Etapa 1 — U1 74LS04 (NOT)<br/>p2=~C p4=~B p6=~A p8=X1 p10=X2"]
    E2["Etapa 2 — U8 74LS86 (XOR)<br/>p3→U1 p9, p6→U1 p11, p8=X3"]
    E3["Etapa 3 — U2,U3 74LS08 (AND)<br/>P1 P2 P3 P4 P5 P6 P7"]
    E4["Etapa 4 — U4,U5,U6,U7 74LS32 (OR)<br/>SEG_A SEG_B SEG_C SEG_D SEG_E SEG_F SEG_G"]
    DISP["Display 7 seg catodo común<br/>R 330 Ohm por segmento<br/>COMUN a GND"]
    DIV["Divisores 5 V → 3.3 V<br/>R 1 k / R 2.2 k"]
    ESP["ESP32<br/>36,39,34,35,32,33,25"]

    F --> DIP
    F -. "+5V / GND" .-> E1
    F -. "+5V / GND" .-> E3
    F -. "+5V / GND" .-> E4
    F -. "GND" .-> ESP
    DIP -->|C, B, A| E1
    DIP -->|C, B, A| E2
    DIP -->|C, B, A| E3
    DIP -->|D, C, B, A| E4
    E2 -->|C⊕A, B⊕A| E1
    E1 -->|~C, ~B, ~A| E3
    E1 -->|~C, ~B, X1, X2| E4
    E2 -->|X3| E4
    E3 -->|P1..P7| E4
    E4 -->|SEG_A..G| DISP
    E4 -->|SEG_A..G| DIV
    DIV -->|3.3 V| ESP
```

### Vista física de los componentes (tipo Tinkercad)

![Mapa físico de protoboard](./mapa_protoboard.png)

El mapa muestra los **dos protoboards unidos**, los 8 DIP con su muesca y pines
numerados, el DIP switch con sus resistencias de 10 kΩ, el display con las 7
resistencias de 330 Ω, los divisores 1 kΩ/2.2 kΩ y el ESP32 con sus GPIOs.
Los integrados, el display, las resistencias y la fuente usan **piezas reales
de la librería Fritzing** (vista *breadboard*), incrustadas en el SVG; el
condensador 104, el DIP switch de 4 posiciones y la placa ESP32 se dibujan con
SVG propio (vectorial, nítido a cualquier zoom). Origen y licencia de las piezas:
[`svgs/README.md`](./svgs/README.md).
Los cables están coloreados por red y cada pin lleva su etiqueta (`~C`, `P4`,
`SEG_E`, …), con la misma paleta que el esquemático general. En la parte inferior
hay una **ficha de componentes ampliados** (DIP con muesca y numeración, DIP
switch con palancas, display con sus segmentos, resistencias con bandas de
color, capacitor cerámico, fuente y ESP32) para identificar cada pieza de un
vistazo.

> La **ubicación física es orientativa**: `context2.txt` no fija filas ni
> columnas. La netlist pin a pin de esta página es la fuente exacta.

> **Convención de símbolos:** un punto de color con borde blanco = **nodo**
> (cables unidos); un cruce de cables **sin punto** = **sin conexión**. La línea
> gris semitransparente es la continuidad interna de la tira de 5 agujeros.
>
> Para armar sin perderse, usa la
> [**guía de armado progresiva**](./assembling-guide.md) (7 pasos) y sus
> diagramas [`pasos/`](./pasos/): en cada paso lo ya cableado se ve atenuado y
> solo el paso actual a color.

**Orden de cableado recomendado** (sigue el de `context2.txt`):

1. Alimentación y tierra común (protoboards unidos, rieles, GND al ESP32).
2. Colocar y energizar los 8 integrados (p14/p7 + condensador de desacoplo).
3. Cablear entradas BCD del DIP switch y las tres negaciones (`~C`, `~B`, `~A`).
4. Cablear las compuertas intermedias XOR/XNOR y AND.
5. Sumar los términos en los 74LS32 para obtener `SEG_A … SEG_G`.
6. Conectar y **probar** el display (sin el ESP32).
7. Montar los divisores de voltaje y conectar el ESP32.

---

## 2. Lista de materiales

| Componente | Cantidad | Notas |
| --- | --- | --- |
| 74LS04 (NOT, 6 inversores) | 1 | U1 |
| 74LS08 (AND, 4 compuertas) | 2 | U2, U3 |
| 74LS32 (OR, 4 compuertas) | 4 | U4, U5, U6, U7 |
| 74LS86 (XOR, 4 compuertas) | 1 | U8 |
| Condensador cerámico 0.1 µF (104) | 8 | uno por chip, entre p14 y p7 |
| Resistencia 330 Ω | 7 | limitadoras del display |
| Resistencia 10 kΩ | 4 | pull-down de D, C, B, A |
| Resistencia 1 kΩ | 7 (+4) | divisores hacia el ESP32 |
| Resistencia 2.2 kΩ | 7 (+4) | divisores hacia el ESP32 |
| DIP switch 4 posiciones | 1 | entradas BCD |
| Display 7 segmentos catodo común | 1 | 10 pines |
| Protoboard | 2 | unidas lateralmente |
| ESP32 | 1 | lectura de los 7 segmentos |
| Fuente de alimentación 5 V | 1 | externa al ESP32 |

---

## 3. Conexiones pin a pin

### 3.1 U1 — 74LS04 (inversores)

| Entrada | Pin entrada | Pin salida | Señal |
| --- | --- | --- | --- |
| C | p1 | p2 | `~C` |
| B | p3 | p4 | `~B` |
| A | p5 | p6 | `~A` |
| X1 (de U8 p3) | p9 | p8 | `X1` = C XNOR A |
| X2 (de U8 p6) | p11 | p10 | `X2` = B XNOR A |

El inversor sobrante (p13 → p12) queda libre.

### 3.2 U8 — 74LS86 (XOR)

| Entradas | Pin salida | Destino | Expresión |
| --- | --- | --- | --- |
| p1 = C, p2 = A | p3 | U1 p9 | `C ⊕ A` (se invierte en U1 → `X1`) |
| p4 = B, p5 = A | p6 | U1 p11 | `B ⊕ A` (se invierte en U1 → `X2`) |
| p9 = C, p10 = B | p8 | U7 p2 | `X3` = C ⊕ B |

La compuerta XOR 4 (p12, p13 → p11) queda libre.

### 3.3 U2 — 74LS08 (AND)

| Entradas | Pin salida | Señal | Expresión |
| --- | --- | --- | --- |
| p1 = `~C`, p2 = `~A` | p3 | `P1` | $\overline{C}\,\overline{A}$ |
| p4 = `~C`, p5 = B | p6 | `P2` | $\overline{C}\,B$ |
| p9 = B, p10 = `~A` | p8 | `P3` | $B\,\overline{A}$ |
| p12 = C, p13 = `~B` | p11 | `P4` | $C\,\overline{B}$ |

### 3.4 U3 — 74LS08 (AND)

| Entradas | Pin salida | Señal | Expresión |
| --- | --- | --- | --- |
| p1 = `P4`, p2 = A | p3 | `P5` | $C\,\overline{B}\,A$ |
| p4 = `~B`, p5 = `~A` | p6 | `P6` | $\overline{B}\,\overline{A}$ |
| p9 = C, p10 = `~A` | p8 | `P7` | $C\,\overline{A}$ |

### 3.5 U4 — 74LS32 (OR) · segmento a, b y parte de c

| Entradas | Pin salida | Señal |
| --- | --- | --- |
| p1 = D, p2 = B | p3 | `t1` |
| p3 (`t1`), p5 = `X1` | p6 | **`SEG_A`** |
| p9 = `~C`, p10 = `X2` | p8 | **`SEG_B`** |
| p12 = C, p13 = `~B` | p11 | `t2` → U5 p1 |

### 3.6 U5 — 74LS32 (OR) · segmentos c, e y parte de d

| Entradas | Pin salida | Señal |
| --- | --- | --- |
| p1 = `t2` (de U4 p11), p2 = A | p3 | **`SEG_C`** |
| p4 = `P1`, p5 = `P3` | p6 | **`SEG_E`** |
| p9 = D, p10 = `SEG_E` | p8 | `t3` → U6 p1 |
| p12 = `P2`, p13 = `P5` | p11 | `t4` → U6 p2 |

### 3.7 U6 — 74LS32 (OR) · segmentos d y f

| Entradas | Pin salida | Señal |
| --- | --- | --- |
| p1 = `t3`, p2 = `t4` | p3 | **`SEG_D`** |
| p4 = D, p5 = `P6` | p6 | `t5` |
| p9 = `P4`, p10 = `P7` | p8 | `t6` |
| p12 = `t5`, p13 = `t6` | p11 | **`SEG_F`** |

### 3.8 U7 — 74LS32 (OR) · segmento g

| Entradas | Pin salida | Señal |
| --- | --- | --- |
| p1 = D, p2 = `X3` | p3 | `t7` |
| p4 = `t7`, p5 = `P3` | p6 | **`SEG_G`** |

Las compuertas OR 3 y 4 (p9/p10/p8 y p12/p13/p11) quedan libres.

### 3.9 Alimentación de los 8 integrados

En **todos** los chips (U1 … U8), con la muesca hacia la izquierda (pin 1 abajo a la izquierda):

| Pin | Conexión |
| --- | --- |
| p14 | +5 V (riel rojo) |
| p7 | GND (riel azul) |
| p14 – p7 | condensador cerámico 0.1 µF (104), lo más cerca posible de los pines |

---

## 4. Display de 7 segmentos (cátodo común)

| Pin del display | Segmento | Origen | Serie |
| --- | --- | --- | --- |
| 7 | a | `SEG_A` (U4 p6) | R 330 Ω |
| 6 | b | `SEG_B` (U4 p8) | R 330 Ω |
| 4 | c | `SEG_C` (U5 p3) | R 330 Ω |
| 2 | d | `SEG_D` (U6 p3) | R 330 Ω |
| 1 | e | `SEG_E` (U5 p6) | R 330 Ω |
| 9 | f | `SEG_F` (U6 p11) | R 330 Ω |
| 10 | g | `SEG_G` (U7 p6) | R 330 Ω |
| 3 y 8 | común | GND | directo, sin resistencia |
| 5 | punto (DP) | — | sin conectar |

---

## 5. Divisores de voltaje y ESP32

Cada salida de segmento se atenúa de 5 V a 3.3 V antes de entrar al ESP32:

```
[SEG_X] ---[ R 1 kΩ ]--- NODO ---[ R 2.2 kΩ ]--- GND
                          |
                          +---- cable al GPIO del ESP32
```

| Señal | GPIO ESP32 | Divisor |
| --- | --- | --- |
| `SEG_A` (U4 p6) | 36 (VP) | 1 kΩ / 2.2 kΩ |
| `SEG_B` (U4 p8) | 39 (VN) | 1 kΩ / 2.2 kΩ |
| `SEG_C` (U5 p3) | 34 | 1 kΩ / 2.2 kΩ |
| `SEG_D` (U6 p3) | 35 | 1 kΩ / 2.2 kΩ |
| `SEG_E` (U5 p6) | 32 | 1 kΩ / 2.2 kΩ |
| `SEG_F` (U6 p11) | 33 | 1 kΩ / 2.2 kΩ |
| `SEG_G` (U7 p6) | 25 | 1 kΩ / 2.2 kΩ |

Opcional (para leer también el estado del DIP switch en la web):

| Señal | GPIO ESP32 | Divisor |
| --- | --- | --- |
| D | 26 | 1 kΩ / 2.2 kΩ |
| C | 27 | 1 kΩ / 2.2 kΩ |
| B | 14 | 1 kΩ / 2.2 kΩ |
| A | 13 | 1 kΩ / 2.2 kΩ |

Además: **GND del riel azul del protoboard → un pin GND del ESP32** (tierra común obligatoria).

---

## 6. Verificación funcional

`python3 project/verificar_decodificador.py` replica el cableado y comprueba la
tabla de verdad completa:

| Dígito | DIP (D C B A) | Segmentos encendidos | | Dígito | DIP (D C B A) | Segmentos encendidos |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 0 0 0 | `abcdef` | | 5 | 0 1 0 1 | `acdfg` |
| 1 | 0 0 0 1 | `bc` | | 6 | 0 1 1 0 | `acdefg` |
| 2 | 0 0 1 0 | `abdeg` | | 7 | 0 1 1 1 | `abc` |
| 3 | 0 0 1 1 | `abcdg` | | 8 | 1 0 0 0 | `abcdefg` |
| 4 | 0 1 0 0 | `bcfg` | | 9 | 1 0 0 1 | `abcdfg` |

Los 10 dígitos decodifican correctamente con el cableado de `context2.txt`.

**Prueba de control en el protoboard**: con la fuente a 5 V y **sin** el ESP32
conectado, mueve el DIP de `0000` a `1001` y comprueba que aparecen 0…9.

---

## 7. Advertencias

> **Nunca** conectes el +5 V de la fuente externa a los pines 3V3 ni VIN del
> ESP32 mientras esté conectado por USB a la computadora. El único enlace entre
> ambos sistemas es **GND**.

- Inserta los integrados **después** de preparar los rieles de +5 V y GND: insertar
  un chip al revés con las alimentaciones conectadas lo destruye.
- La muesca de los DIP de 74LS queda hacia la izquierda (pin 1 abajo a la izquierda).
- Con el display conectado a 5 V, los segmentos ya trabajan a ~4.6 V; los divisores
  son solo para proteger las entradas de 3.3 V del ESP32.
- Si un segmento no enciende o se queda prendido, revisa primero el display
  (catodo común) y las 7 resistencias de 330 Ω.

---

## 8. Regenerar el esquemático

```bash
make esquema              # esquematico general (SVG + PNG) + verificacion
make esquema-protoboard   # mapa fisico tipo Tinkercad (SVG + PNG)
```

O directamente:

```bash
python3 project/generar_esquematico.py
inkscape project/esquematico_conexiones.svg --export-filename=project/esquematico_conexiones.png --export-width=1920
python3 project/generar_mapa_protoboard.py
inkscape project/mapa_protoboard.svg --export-filename=project/mapa_protoboard.png --export-width=3582
python3 project/verificar_decodificador.py
```
