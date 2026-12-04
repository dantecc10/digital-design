# Diseño Digital

Repositorio de la asignatura **Diseño Digital**, enfocado en el diseño de circuitos lógicos combinacionales, secuenciales, lenguajes de descripción de hardware (VHDL) y su implementación física en FPGAs (Digilent Nexys 4 DDR) con Xilinx Vivado.

---

## 📚 Documentación y Síntesis de Bibliografía

Se ha estructurado y sintetizado la bibliografía oficial del curso en guías técnicas en formato Markdown dentro del directorio [`docs/`](./docs/README.md):

* 📖 [**Índice Maestro y Matriz de Prácticas**](./docs/README.md): Guía de navegación general y tabla de correspondencia entre prácticas y bibliografía.
* 🏛️ [**Pilar 1 — Teoría de Diseño Digital (Morris Mano)**](./docs/01_teoria_diseno_digital_morris_mano.md): Sistemas binarios, álgebra booleana, K-maps, bloques combinacionales/secuenciales, FSMs y familias lógicas.
* ⚡ [**Pilar 2 — Dispositivos Lógicos Programables (PLDs y FPGAs)**](./docs/02_arquitectura_plds_y_fpgas.md): Matrices AND/OR, PROM, PAL, PLA, GAL, macroceldas OLMC, tecnologías de memoria y CPLDs vs FPGAs.
* 💻 [**Pilar 3 — Guía Maestra de VHDL**](./docs/03_guia_lenguaje_vhdl.md): Concurrencia, procesos secuenciales, contadores, máquinas de estados (Moore/Mealy), metodología ASM y testbenches.
* 🛠️ [**Pilar 4 — Referencia de Hardware Nexys 4 DDR**](./docs/04_referencia_hardware_nexys4_ddr.md): Manual de pines, periféricos (switches, LEDs, displays 7-seg multiplexados, 100 MHz clock) y plantilla XDC maestra.
* 🚀 [**Pilar 5 — Tutorial de Flujo de Diseño en Vivado**](./docs/05_tutorial_vivado_flujo_diseno.md): Guía paso a paso para crear proyectos, sintetizar, implementar, generar bitstream y programar la FPGA.
* 🐧 [**Entorno libre en Linux (openXC7)**](./docs/06_entorno_libre_openxc7_linux.md): Instalar GHDL, Yosys, nextpnr y openFPGALoader con un comando, y trabajar con VHDL en la Nexys 4 DDR sin Vivado ni Windows.
* 🧩 [**Esquemático del proyecto: decodificador BCD → 7 segmentos (74LS) + ESP32**](./project/esquematico_conexiones.md): Diagrama del circuito, **mapa físico tipo Tinkercad**, netlist pin a pin de los 8 integrados, tabla del display, divisores de voltaje hacia el ESP32 y verificación funcional de los 10 dígitos.
* 📝 **[Entrega del proyecto para continuar el trabajo](./docs/08_proyecto_decodificador_bcd_7_segmentos.md)**: estado actual, artefactos, resumen lógico, verificación y trabajo pendiente (montaje, firmware del ESP32, revisión de tensiones).
* 🔧 [**Guía de armado progresiva (7 pasos)**](./project/assembling-guide.md): monta el protoboard paso a paso (componentes → alimentación → BCD → lógica → OR → display → divisores/ESP32) con los diagramas de [`project/pasos/`](./project/pasos/) y la convención de símbolos (nodo vs cruce).

---

## 🛠️ Entorno de trabajo (sin Vivado)

El temario y la bibliografía se explican con Vivado, pero la parte práctica se
puede hacer **entamente en Linux** con el toolchain abierto openXC7: GHDL para
simular, Yosys para sintetizar, nextpnr-xilinx para implementar y
openFPGALoader para grabar la Nexys 4 DDR.

```bash
bash tools/setup/bootstrap-openxc7.sh   # instalación (una vez)
make doctor                             # comprobar el entorno y la placa
make test                               # simular los testbenches
make ejemplo                            # generar el primer .bit
```

Detalle completo, resolución de problemas y guía de prácticas en
[**docs/06_entorno_libre_openxc7_linux.md**](./docs/06_entorno_libre_openxc7_linux.md).

El XDC de la placa (`constraints/nexys4ddr-master.xdc`) está adaptado a
nextpnr y se puede usar **completo** en todas las prácticas: los puertos que
tu diseño no declare se ignoran solos.

---

## 🧪 Simulación de prácticas (sin placa)

Cada práctica tiene su testbench con `assert` y se ejecuta con GHDL. No hace
falta conectar la Nexys para comprobar que el circuito funciona.

```bash
make doctor                 # herramientas, XDC, chipdb y placa
make list                   # prácticas y testbenches descubiertos
make test                   # regresión de TODOS los testbenches
make test-json              # + informe-simulacion.json
make sim P=p07_flipflops TB=banco_ff_tb.vhd
make ejemplo                # bitstream de referencia
```

| Práctica | Tema | Generics configurables |
| --- | --- | --- |
| [`p01_compuertas`](./practicas/p01_compuertas/README.md) | compuertas básicas | — |
| [`p02_formas_canonicas`](./practicas/p02_formas_canonicas/README.md) | minitérminos y K-map | — |
| [`p03_sumador`](./practicas/p03_sumador/README.md) | sumador ripple-carry | — |
| [`p04_comparador`](./practicas/p04_comparador/README.md) | comparador de magnitud | — |
| [`p05_decodificador`](./practicas/p05_decodificador/README.md) | decodificador 3:8 | — |
| [`p06_multiplexor`](./practicas/p06_multiplexor/README.md) | MUX 4:1 combinacional | — |
| [`p07_flipflops`](./practicas/p07_flipflops/README.md) | D, JK y T | `DIVISOR` |
| [`p08_registros_contadores`](./practicas/p08_registros_contadores/README.md) | shift register + contador mod-N | `DIVISOR`, `MODULO` |
| [`p09_fsm`](./practicas/p09_fsm/README.md) | detector 1011 Moore vs Mealy | `DIVISOR` |
| [`ejemplo_contador`](./practicas/ejemplo_contador/README.md) | contador BCD + display | — |

Guía completa para escribir testbenches y leer ondas:
[**docs/07_simulacion_de_practicas.md**](./docs/07_simulacion_de_practicas.md).

### Simulador visual

```bash
npm install --prefix web
make web         # http://localhost:8000
make web-test    # comprueba la API
```

La interfaz web lista las prácticas desde sus `practica.json`, permite cambiar
los generics, lanza la simulación con GHDL en el servidor y muestra las ondas
y el log de aserciones. También incluye un playground de compuertas que
calcula tablas de verdad en el navegador, sin toolchain.

### Proyecto: monitorización con ESP32

El proyecto de decodificador BCD → 7 segmentos se puede monitorizar por WiFi:
la ESP32 lee los 7 segmentos y el DIP del circuito, los envía al backend y el
front los muestra en tiempo real.

```bash
# 1. firmware: project/esp32/secrets.h.example -> secrets.h, y subir el .ino
# 2. backend escuchando en la red local:
ESP_TOKEN=cambia-esto python3 web/backend/server.py --host 0.0.0.0 --port 8000
# 3. front: pestaña "Proyecto ESP32" en http://localhost:8000
```

Detalles: [`project/esp32/README.md`](./project/esp32/README.md) y
[`docs/08_proyecto_decodificador_bcd_7_segmentos.md`](./docs/08_proyecto_decodificador_bcd_7_segmentos.md).

---

## Temario

1. Introducción a los circuitos digitales
  1. Introducción a los circuitos integrados
  2. Dispositivos lógicos programables

2. Implementación de funciones booleanas
  1. Propiedades y teoremas del álgebra booleana
  2. Implementación y funciones del álgebra booleana
  3. Formas canónicas y estándar (Minitérminos / Maxitérminos)
  4. Minimización por mapas de Karnaugh y compuertas lógicas

3. Circuitos combinacionales y aritméticos
  1. Sumadores, restadores y comparadores
  2. Decodificadores, codificadores y multiplexores

4. Circuitos secuenciales síncronos
  1. Latches y flip-flops
  2. Análisis y diseño de máquinas de estados finitas (FSM)
  3. Registros de desplazamiento y contadores

## Exámenes
Primer examen: funciones booleanas
Segundo examen: circuitos combinacionales
Tercer examen: circuitos secuenciales

## Criterios de evaluación

| Criterio | Valor |
| --- | --- |
| Proyecto | 20% |
| Prácticas | 20% |
| Tareas | 20% |
| Exámenes | 40% |

## Equipos

4-5 integrantes

**Materiales necesarios**

Circuitos integrados TTL

- 7400 (compuerta NAND)
- 7402 (NOR)
- 7404 (inversores)
- 7408 (AND)
- 7432 (OR)
- 7486 (XOR)
- Protoboard
- LED
- Resistencias 330 $\Omega$ o 220 $\Omega$

$P = D \cdot I$

## Operaciones lógicas

- Suma lógica
- Producto lógico.

El falso se asociará con el 0, y el verdadero con un 1.

### Axiomas del álgebra booleana (Postulados de Huntington)

1. **Cierre**:
- Si $x, y \in S$, entonces $x + y \in S$ y $x \cdot y \in S$

2. **Identidad**:
- $x + 0 = x$
- $x \cdot 1 = x$

3. **Conmutatividad**:
- $x + y = y + x$
- $x \cdot y = y \cdot x$

4. **Distributiva**:
- $x \cdot (y + z) = (x \cdot y) + (x \cdot z)$
- $x + (y \cdot z) = (x + y) \cdot (x + z)$

5. **Complemento**:
- $x + x' = 1$
- $x \cdot x' = 0$ 
- donde $x'$ es la negación de $x$.

### Teoremas del álgebra booleana

1. **Idempotencia**:
- $x + x = x$
- $x = x + x$
- $x \cdot x = x$
- $x = x \cdot x$

2. **Elementos nulos (dominación)**:
- $x + 1 = 1$
- $x \cdot 0 = 0$

3. **Involución (doble negación)**:
- $(x')' = x$

4. **Absorción**:
- $x + (x \cdot y) = x$
- $x \cdot (x + y) = x$

5. **Asociatividad**:
- $x + (y + z) = (x + y) + z$
- $x \cdot (y \cdot z) = (x \cdot y) \cdot z$

6. **Leyes de De Morgan**:
- $(x + y)' = x' \cdot y'$
- $(x \cdot y)' = x' + y'$

