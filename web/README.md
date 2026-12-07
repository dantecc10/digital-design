# Simulador visual de prácticas

Interfaz web para simular las prácticas de **Diseño Digital** sin abrir un
terminal. Usa los mismos Makefiles y el mismo GHDL que `make test`, así que lo
que ves en el navegador es exactamente lo que pasaría en la línea de comandos.

## Arquitectura

```
web/
├── backend/
│   ├── server.py      API + servidor de archivos estáticos (Python, sin deps)
│   └── test_api.py    pruebas de humo de la API
├── src/
│   ├── App.jsx        layout, pestañas y carga de prácticas
│   ├── api.js         cliente de la API
│   ├── components/
│   │   ├── PracticaList.jsx
│   │   ├── PracticaDetalle.jsx
│   │   ├── WaveformViewer.jsx
│   │   └── Playground.jsx
│   └── styles.css
├── dist/              frontend compilado (generado por Vite)
└── Makefile
```

El backend lee `practicas/*/practica.json` para construir la interfaz y, al
pulsar *Simular*, ejecuta:

```
make -C practicas/<id> sim TB=<tb> FORCE_SIM=1 SIM_ARGS="-gNOMBRE=valor"
```

Después convierte el VCD con `tools/vcd2json.py` y devuelve señales,
transiciones y el log de GHDL. Solo acepta prácticas, testbenches y genéricos
declarados en el manifiesto.

## Puesta en marcha

Desde la raíz del repositorio:

```bash
make web         # desarrollo: backend :8000 + Vite :5173
```

O solo el frontend compilado, servido por el backend:

```bash
cd web
make build
make serve       # http://localhost:8000
```

Para comprobar la API sin navegador:

```bash
make web-test
```

## Qué se puede hacer

- **Simulador:** elegir práctica y testbench, cambiar genéricos, lanzar la
  simulación y ver las ondas con zoom, además del log de aserciones.
- **Diagrama:** se genera automáticamente a partir de los puertos del
  `practica.json`.
- **Playground:** construir un circuito combinacional con compuertas
  AND/OR/XOR/NAND/NOR/NOT, ver el circuito y su tabla de verdad al instante,
  sin toolchain. El botón *Cargar ejemplo: sumador* monta un sumador de 1 bit.
- **Proyecto ESP32:** ver lo que la ESP32 lee del circuito físico (display de
  7 segmentos, dígito, DIP switch, RSSI) y el historial de lecturas. Incluye un
  simulador de DIP para probar el backend sin montar el circuito.

## API

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/api/health` | versiones de GHDL/Yosys y número de prácticas |
| GET | `/api/practicas` | lista de manifiestos |
| GET | `/api/practicas/{id}` | manifiesto + README |
| POST | `/api/simular` | `{practica, testbench, generics}` → onda + log |
| GET | `/api/esp/config` | tabla de verdad y configuración del decodificador |
| GET | `/api/esp/estado` | última lectura + historial en memoria |
| GET | `/api/esp/historico?n=50` | últimas `n` lecturas (las más recientes primero) |
| POST | `/api/esp/lectura` | lectura de la ESP32 (`X-ESP-Token` si `ESP_TOKEN` está definido) |
| POST | `/api/esp/limpiar` | vacía el historial |
| GET | `/api/pasos` | los 7 pasos de montaje (título, tareas y ruta de imagen) |
| GET | `/pasos/paso_N.svg` / `.png` | diagramas progresivos de montaje |
| GET | `/proyecto/<archivo>` | artefactos de `project/` (mapa, guía, esquemático) |

### Referencia a la API (configuración)

Hay **un único punto por lado** para decidir a qué API se apunta:

| Lado | Dónde se configura | Valor por defecto |
| --- | --- | --- |
| Frontend compilado | `VITE_API_BASE` en `web/.env` (lee `src/config.js`) | vacío → rutas relativas `/api/...` |
| Desarrollo (Vite) | `API_BACKEND` en `web/.env` (lee `vite.config.js`) | `http://localhost:8000` |
| ESP32 | `SERVIDOR_URL` en `project/esp32/secrets.h` | `https://digital-design.castelancarpinteyro.com` |

Copia `web/.env.example` como `web/.env` si necesitas cambiarlos. `VITE_API_BASE`
se lee **en tiempo de compilación**: tras editarlo hay que ejecutar `npm run build`.

En producción con nginx basta con dejar `VITE_API_BASE` vacío: el frontend se
sirve en el mismo dominio que la API y `location ^~ /api/` reenvía a
`127.0.0.1:1900`. El firmware ESP32 usa el dominio público **sin puerto** porque
1900 es interno.

### Avisos por correo (dígitos 5 y 6)

Cuando llega una lectura con dígito **5** se envía un correo a
`isracuahutle5@gmail.com`; con el dígito **6**, a `dantecc10@gmail.com`.
Aplica a lecturas reales, al simulador de DIP del front y al sketch de prueba.

Las credenciales SMTP se leen del entorno (en el servidor, desde
`/opt/digital-design/web/.env.smtp`, permisos `600`, **no versionado**).
Plantilla: [`web/.env.smtp.example`](./.env.smtp.example). Para no inundar la
bandeja, hay un enfriamiento de `CORREO_COOLDOWN_S` segundos por dígito
(300 por defecto; pon `0` para avisar en cada lectura). El envío va en un hilo
aparte y un fallo SMTP no afecta a la API.

Estado de la configuración (sin revelar la contraseña):
`GET /api/correo/config`.

Las lecturas de la ESP32 se guardan en `project/esp32/datos.jsonl` (o en la
ruta indicada con `--datos` / `ESP_DATOS`). Para que la ESP32 pueda llegar al
backend desde la red local, arráncalo con `--host 0.0.0.0`.

Ejemplo:

```bash
curl -s http://localhost:8000/api/simular \
  -H 'Content-Type: application/json' \
  -d '{"practica":"p07_flipflops","testbench":"banco_ff_tb.vhd","generics":{"DIVISOR":3}}'
```
