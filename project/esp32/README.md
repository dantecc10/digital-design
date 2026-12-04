# Firmware ESP32 — decodificador BCD → 7 segmentos

Sketch de Arduino para la **ESP32 DevKit** que lee el estado del circuito
físico (los 7 segmentos y, opcionalmente, el DIP switch) y lo envía al backend
del repositorio para que el front lo muestre.

```
circuito 74LS ── divisores 1 kΩ/2.2 kΩ ── GPIO ESP32 ── WiFi ── POST /api/esp/lectura ── backend ── front
```

## Conexiones

| Señal | GPIO | Nota |
| --- | --- | --- |
| `SEG_A` … `SEG_G` | 36, 39, 34, 35, 32, 33, 25 | cada uno con su divisor 5 V → 3.3 V |
| `DIP` D, C, B, A | 26, 27, 14, 13 | opcionales, con su divisor |
| GND del protoboard | GND | **tierra común obligatoria** |
| — | 3V3 / VIN | **nunca** conectes el +5 V de la fuente aquí |

> GPIO 34, 35, 36 y 39 son **solo entrada** y no tienen pull-up interno.

## Puesta en marcha

1. Copia el ejemplo de configuración y rellénalo:

   ```bash
   cp project/esp32/secrets.h.example project/esp32/secrets.h
   # edita WIFI_SSID, WIFI_PASSWORD, SERVIDOR_URL y ESP_TOKEN
   ```

2. En el IDE de Arduino (o con `arduino-cli`), selecciona la placa
   **ESP32 DevModule** y sube `esp32_decodificador.ino`.

3. **Endpoint de destino (producción).** El sketch hace:

   ```
   POST https://digital-design.castelancarpinteyro.com/api/esp/lectura
   ```

   `SERVIDOR_URL` ya viene con ese dominio en `secrets.h.example` y la ruta
   `/api/esp/lectura` está definida como `ENDPOINT_LECTURA` en el `.ino`.
   **No pongas `:1900`**: el backend escucha en `127.0.0.1:1900` detrás de nginx
   y ese puerto no está abierto al exterior. El dominio público es la única
   forma de llegar.

   `ESP_TOKEN` queda vacío porque el backend desplegado arranca sin ese token.
   Si levantas un backend propio con token, pon el mismo valor en `secrets.h`.

   Para probar en local, con el backend en tu PC y la placa en la misma red:

   ```bash
   python3 web/backend/server.py --host 0.0.0.0 --port 8000
   ```

   y cambia `SERVIDOR_URL` por `http://IP_DE_TU_PC:8000`.

4. Abre el monitor serie (115200): al arrancar imprime la URL completa del
   endpoint y si lleva token. En cada envío muestra el dígito; si falla,
   imprime el código HTTP devuelto. El LED integrado (GPIO 2) parpadea en cada
   lectura aceptada.

### Solución rápida de problemas

| Síntoma en el monitor serie | Causa probable |
| --- | --- |
| `HTTP 401` | El backend exige token y `ESP_TOKEN` no coincide |
| `HTTP 404` | URL mal escrita o nginx no reenvía `/api/` al puerto 1900 |
| `HTTP 000` / `Fallo al enviar` | Sin WiFi, dominio incorrecto o fallo TLS sobre HTTPS |
| `No hay WiFi; se reintentara.` | SSID/contraseña erróneos o red fuera de alcance |
| `WiFi OK` pero no llegan lecturas | Revisa que el dominio resuelva y que `/api/esp/lectura` responda 200 desde un navegador |

## Formato de envío

```json
POST /api/esp/lectura
{
  "dispositivo": "esp32-decodificador",
  "segmentos": {"A":1,"B":1,"C":1,"D":1,"E":1,"F":1,"G":0},
  "dip": {"D":0,"C":0,"B":0,"A":0},
  "digito": 0,
  "rssi": -57
}
```

La ESP32 envía:

- al arrancar (cuando ya tiene WiFi);
- cuando cambia el dígito leído;
- un latido cada 30 s aunque no cambie.

El backend valida el patrón de segmentos contra la tabla de verdad y devuelve
`{"ok":true,"digito":0,...}`. Si el patrón no corresponde a ningún dígito,
marca la lectura como `valido: false` (el front la muestra en rojo).

## Verificar sin hardware

El front tiene una pestaña **Proyecto ESP32** con un simulador de DIP que envía
lecturas de prueba al mismo endpoint, para probar backend y front sin montar el
circuito.
