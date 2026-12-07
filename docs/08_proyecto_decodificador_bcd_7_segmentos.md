# 08 — Proyecto: decodificador BCD a 7 segmentos (74LS) + ESP32

**Estado:** documentación, esquemáticos, firmware de la ESP32, API y front listos; pendiente el montaje físico y la subida del firmware a la placa.
**Fecha de entrega:** 2026-12-03.
**Audiencia:** compañero/a que continuará el proyecto.
**Fuentes originales:** [`project/context1.txt`](../project/context1.txt) (secuencia de cableado) y
[`project/context2.txt`](../project/context2.txt) (guía completa de conexiones).

---

## 1. Objetivo del proyecto

Mostrar en un **display de 7 segmentos de cátodo común** el dígito decimal
seleccionado con un **DIP switch de 4 posiciones** (entrada BCD `D C B A`,
pesos 8-4-2-1), implementando la decodificación con lógica TTL de la serie
74LS en protoboard, y enviar el estado de los 7 segmentos a un **ESP32** para
su lectura (monitorización serie/web).

La cadena completa es:

```
DIP switch (BCD) → inversores/XOR → productos AND → sumas OR
                 → display 7 segmentos (330 Ω)
                 → divisores 1 kΩ / 2.2 kΩ → GPIOs del ESP32
```

---

## 2. Qué está terminado

| Entregable | Estado | Dónde está |
| --- | --- | --- |
| Guía de conexión pin a pin del circuito | ✅ validada | [`project/context2.txt`](../project/context2.txt) |
| Documento de conexiones con netlist completa | ✅ | [`project/esquematico_conexiones.md`](../project/esquematico_conexiones.md) |
| Esquemático lógico por etapas (SVG/PNG + generador Python) | ✅ | [`project/esquematico_conexiones.svg`](../project/esquematico_conexiones.svg), `.png`, [`generar_esquematico.py`](../project/generar_esquematico.py) |
| Mapa físico tipo Tinkercad (condensador vectorial propio) | ✅ | [`project/mapa_protoboard.svg`](../project/mapa_protoboard.svg), `.png` |
| Copia del mapa original de la compañera (sin correcciones) | ✅ | [`project/mapa_protoboard_original.svg`](../project/mapa_protoboard_original.svg), `.png` |
| Piezas gráficas y atribución de licencia | ✅ | [`project/svgs/README.md`](../project/svgs/README.md) |
| Verificación funcional de los 10 dígitos | ✅ 0 errores | [`project/verificar_decodificador.py`](../project/verificar_decodificador.py) |
| Generadores reproducibles integrados en `make` | ✅ | `make esquema`, `make esquema-protoboard` |
| API desplegada en el servidor (systemd, puerto 1900) | ✅ | `digital-design-api.service` en `/opt/digital-design` |
| Endpoint ESP32 documentado explícitamente | ✅ | [`project/esp32/README.md`](../project/esp32/README.md) y `secrets.h.example` |
| Firmware ESP32 (Arduino) que lee el circuito y envía por WiFi | ✅ | [`project/esp32/`](../project/esp32/README.md) |
| API del backend que recibe y guarda las lecturas | ✅ | [`web/backend/server.py`](../web/backend/server.py) |
| Front que muestra el estado y el historial | ✅ | pestaña **Proyecto ESP32** en [`web/`](../web/README.md) |
| Montaje físico en protoboard | ⏳ pendiente | — |

> **Estado en git:** el directorio `project/` ya fue incorporado al repositorio
> en el commit `1104590 avances`. Este documento (`docs/08_...md`) y los cambios
> en `README.md` / `docs/README.md` están pendientes de commitear: inclúyelos al
> entregar el trabajo.

---

## 3. Material y distribución física

**Integrados (8):**

| Referencia | Circuito | Función en el proyecto |
| --- | --- | --- |
| U1 | 74LS04 | inversores `~C`, `~B`, `~A` + XNOR (`X1`, `X2`) |
| U2, U3 | 74LS08 | productos `P1`…`P7` |
| U4…U7 | 74LS32 | sumas OR de los 7 segmentos |
| U8 | 74LS86 | XOR (`X3`) y entrada cruda de los XNOR |

**Pasivos y periféricos:** DIP switch 4 posiciones; display 7-seg cátodo común
(10 pines); 8 condensadores 0.1 µF (104); 4 resistencias 10 kΩ (pull-down);
7 resistencias 330 Ω (display); 7 pares 1 kΩ + 2.2 kΩ (divisores) más 4 pares
opcionales para leer el DIP; 2 protoboards unidas; ESP32; fuente externa 5 V.

El mapa físico propone una **ubicación orientativa** (la guía original no fija
filas/columnas): DIP switch, U1, U8, U2, U3 y display en la protoboard 1; U4…U7
y la zona de divisores en la protoboard 2; ESP32 fuera de las placas. La
netlist exacta está en [`project/esquematico_conexiones.md`](../project/esquematico_conexiones.md).

---

### Armado paso a paso

El mapa completo tiene todos los cables a la vez y puede abrumar. Para montar
con calma usa la **guía progresiva** de 7 pasos
([`project/assembling-guide.md`](../project/assembling-guide.md)) y sus
diagramas ([`project/pasos/`](../project/pasos/)): en cada paso lo ya cableado
se ve atenuado y solo el paso actual a color. También hay un selector en la
pestaña **Montaje por pasos** del front. Se generan con `make pasos`.

---

## 4. Resumen lógico del decodificador

Señales intermedias (verificadas contra el cableado de `context2.txt`):

```
X1 = ¬(C ⊕ A)      X2 = ¬(B ⊕ A)      X3 = C ⊕ B
P1 = ¬C·¬A         P2 = ¬C·B          P3 = B·¬A      P4 = C·¬B
P5 = C·¬B·A        P6 = ¬B·¬A         P7 = C·¬A
```

Salidas de segmento (display de cátodo común, segmento encendido = 1):

| Segmento | Expresión | Salida física |
| --- | --- | --- |
| a | $D + B + X_1$ | U4 p6 → display p7 |
| b | $\overline{C} + X_2$ | U4 p8 → display p6 |
| c | $C + \overline{B} + A$ | U5 p3 → display p4 |
| d | $D + \text{SEG\_E} + P_2 + P_5$ | U6 p3 → display p2 |
| e | $P_1 + P_3$ | U5 p6 → display p1 |
| f | $D + P_6 + P_4 + P_7$ | U6 p11 → display p9 |
| g | $D + X_3 + P_3$ | U7 p6 → display p10 |

Comunes del display: pines 3 y 8 a GND; pin 5 (DP) libre. Cada segmento lleva
una resistencia de 330 Ω en serie.

**Cableado hacia el ESP32:** cada segmento pasa por un divisor
`SEG_X → R 1 kΩ → nodo → R 2.2 kΩ → GND`; el nodo alimenta el GPIO.

| SEG_A | SEG_B | SEG_C | SEG_D | SEG_E | SEG_F | SEG_G |
| --- | --- | --- | --- | --- | --- | --- |
| GPIO 36 (VP) | GPIO 39 (VN) | GPIO 34 | GPIO 35 | GPIO 32 | GPIO 33 | GPIO 25 |

Opcional (lectura del DIP en la web): D→26, C→27, B→14, A→13 con divisores
idénticos. **GND del protoboard → GND del ESP32** es obligatorio (tierra común).

---

## 5. Verificación ya realizada

Se simuló el cableado exacto de `context2.txt` con
[`project/verificar_decodificador.py`](../project/verificar_decodificador.py)
(Python puro, sin dependencias). La tabla de verdad completa dio **0 fallos**:

| Dígito | D C B A | Segmentos | Dígito | D C B A | Segmentos |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 0 0 0 | `abcdef` | 5 | 0 1 0 1 | `acdfg` |
| 1 | 0 0 0 1 | `bc` | 6 | 0 1 1 0 | `acdefg` |
| 2 | 0 0 1 0 | `abdeg` | 7 | 0 1 1 1 | `abc` |
| 3 | 0 0 1 1 | `abcdg` | 8 | 1 0 0 0 | `abcdefg` |
| 4 | 0 1 0 0 | `bcfg` | 9 | 1 0 0 1 | `abcdfg` |

```bash
python3 project/verificar_decodificador.py     # imprime la tabla y el resultado
```

**Conclusión:** el guide de conexiones no tiene errores de lógica; no hace falta
corregir la netlist. La prueba física pendiente es mover el DIP de `0000` a
`1001` con la fuente a 5 V y **sin el ESP32 conectado**, comprobando que aparecen
del 0 al 9.

---

## 6. Cómo regenerar los diagramas

```bash
make esquema             # SVG + PNG del esquemático lógico, y verificación
make esquema-protoboard  # SVG + PNG del mapa físico
```

Herramientas necesarias: **Python 3** (stdlib, sin dependencias) para generar ambos
SVG ([`project/generar_esquematico.py`](../project/generar_esquematico.py) y
[`project/generar_mapa_protoboard.py`](../project/generar_mapa_protoboard.py)) e
**Inkscape** (`inkscape`) para rasterizar los PNG. El mapa físico incrusta los SVG
de [`project/svgs/`](../project/svgs/README.md) en base64 con `xlink:href` para
que el resultado sea autocontenido.

> Las piezas Fritzing son CC BY-SA 3.0; la atribución está en
> `project/svgs/README.md` y al pie del mapa generado. Si se cambian las piezas,
> actualiza también la atribución.

---

## 7. Sistema ESP32 → API → front

El circuito físico ya se puede monitorizar por WiFi. La cadena completa:

```
74LS + display ── divisores ── GPIO ESP32 ── WiFi ── POST /api/esp/lectura
                                                          │
                                                   backend (Python)
                                                          │
                                                  front (pestaña Proyecto ESP32)
```

**Firmware** ([`project/esp32/`](../project/esp32/README.md)): sketch de Arduino
que lee los 7 segmentos (GPIO 36, 39, 34, 35, 32, 33, 25) y el DIP (26, 27, 14,
13), decodifica el dígito con la tabla de verdad y lo envía al backend. Envía al
arrancar, cuando cambia el dígito y un latido cada 30 s. Configúralo copiando
`secrets.h.example` a `secrets.h` (SSID, password, URL del backend y token).

**Endpoint de producción (explícito):** el sketch hace POST a
`https://digital-design.castelancarpinteyro.com/api/esp/lectura`. `SERVIDOR_URL`
ya trae ese dominio y la ruta `/api/esp/lectura` es la constante
`ENDPOINT_LECTURA` del `.ino`. **No usar `:1900`**: el backend está en
`127.0.0.1:1900` detrás de nginx y ese puerto no es público. El monitor serie
imprime la URL al arrancar y el código HTTP si falla; la tabla de síntomas está
en [`project/esp32/README.md`](../project/esp32/README.md).

**Backend** ([`web/backend/server.py`](../web/backend/server.py)):

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/esp/lectura` | recibe la lectura, la valida y la guarda |
| GET | `/api/esp/estado` | última lectura + historial en memoria |
| GET | `/api/esp/historico?n=50` | últimas `n` lecturas |
| POST | `/api/esp/limpiar` | vacía el historial |
| GET | `/api/esp/config` | tabla de verdad y configuración |

**Avisos por correo:** al recibir el dígito **5** se envía un correo a
`isracuahutle5@gmail.com` y con el **6** a `dantecc10@gmail.com` (tanto para
lecturas reales como para las del simulador de DIP y el sketch de prueba).
Credenciales SMTP en el servidor, en `/opt/digital-design/web/.env.smtp`
(plantilla en [`web/.env.smtp.example`](../web/.env.smtp.example)); no se
versionan. Enfriamiento de 300 s por dígito (`CORREO_COOLDOWN_S=0` para avisar
siempre). Estado consultable en `GET /api/correo/config`.

Las lecturas se guardan en `project/esp32/datos.jsonl`. Para que la ESP32 llegue
al backend desde la red local:

```bash
ESP_TOKEN=cambia-esto python3 web/backend/server.py --host 0.0.0.0 --port 8000
```

El `ESP_TOKEN` del backend y el de `secrets.h` deben coincidir.

**Prueba sin circuito:** [`test_endpoint/test_endpoint.ino`](../project/esp32/test_endpoint/test_endpoint.ino)
envía lecturas programadas 0…9 + un patrón inválido cada 5 s al mismo endpoint,
sin leer GPIOs. El token ESP32 es **opcional** (`ESP_TOKEN ""` → sin cabecera
`X-ESP-Token`), y el backend desplegado no lo exige. Instrucciones en
[`project/esp32/README.md`](../project/esp32/README.md).

**Front** ([`web/`](../web/README.md)): pestaña **Proyecto ESP32** con el display
de 7 segmentos, el dígito decodificado, el DIP switch, los GPIOs, el historial y
un simulador de DIP para probar sin hardware.

## 8. Trabajo pendiente para quien continúe

1. **Commitear `project/`** (ver aviso de la sección 2). Es lo primero.
2. **Armar y probar el circuito físico** siguiendo el orden de `context2.txt`:
   rieles → energizar chips → entradas BCD → lógica intermedia → OR → display →
   divisores → ESP32. Verificar el punto de control 0…9 antes de conectar el
   ESP32.
3. **Revisar el nivel de tensión de los divisores.** Con 5 V exactos a la entrada,
   `1 kΩ / 2.2 kΩ` da `5 · 2.2/3.2 ≈ 3.44 V`, ligeramente sobre el límite de
   3.3 V del ESP32. La salida típica de un 74LS es ~3.5 V (el nodo queda ≈2.4 V),
   pero **medir con multímetro**; si hace falta, subir la resistencia inferior a
   2.4 kΩ o añadir un limitador/Zener de 3.3 V.
4. **Configurar `secrets.h`** con el SSID y la password; `SERVIDOR_URL` ya apunta
   al endpoint de producción y `ESP_TOKEN` va vacío (ver
   [`project/esp32/`](../project/esp32/README.md)). Subir el firmware y comprobar
   en el monitor serie que imprima la URL y un `HTTP 200`.
5. **(Opcional) añadir un modelo VHDL + testbench** del decodificador dentro de
   `practicas/`, para comparar la implementación TTL con la sintetizable en la
   Nexys 4 DDR. Plantillas y flujo en
   [`03_guia_lenguaje_vhdl.md`](./03_guia_lenguaje_vhdl.md) y
   [`07_simulacion_de_practicas.md`](./07_simulacion_de_practicas.md).
6. **(Opcional) integrar el proyecto en el simulador web** (`web/`): el repo ya
   tiene API y playground de compuertas; se podría añadir un panel con la tabla
   de verdad del decodificador del proyecto.
7. **Documentar el resultado final** (fotos del montaje, capturas de la web,
   mediciones) añadiendo una sección a este mismo documento.

---

## 9. Advertencias eléctricas (no omitir)

- **Nunca** conectar el +5 V de la fuente externa a 3V3 ni VIN del ESP32 mientras
  esté conectado por USB a la PC. El único enlace entre ambos sistemas es **GND**.
- Insertar los integrados **después** de preparar los rieles: un chip al revés con
  alimentación conectada se destruye.
- Muesca de los DIP hacia la **izquierda** (pin 1 abajo a la izquierda).
- Los 8 chips llevan p14 → +5 V, p7 → GND y un capacitor 0.1 µF entre ambos,
  lo más cerca posible del integrado.

---

## 10. Referencias

- Guía de conexión original: [`project/context2.txt`](../project/context2.txt).
- Netlist completa y tablas: [`project/esquematico_conexiones.md`](../project/esquematico_conexiones.md).
- Mapa físico: [`project/mapa_protoboard.svg`](../project/mapa_protoboard.svg).
- Piezas gráficas y licencias: [`project/svgs/README.md`](../project/svgs/README.md).
- Teoría de decodificadores y K-map: [`01_teoria_diseno_digital_morris_mano.md`](./01_teoria_diseno_digital_morris_mano.md).
- Simulación y testbenches: [`07_simulacion_de_practicas.md`](./07_simulacion_de_practicas.md).
- Comandos disponibles: `make` (lista todos los objetivos).
