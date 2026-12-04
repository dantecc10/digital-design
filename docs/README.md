# Índice Maestro de Bibliografía y Documentación de Clase
**Materia:** Diseño Digital  
**Plataforma de Laboratorio:** Digilent Nexys 4 DDR (Xilinx Artix-7 `XC7A100T-1CSG324C`)  
**Entorno de Desarrollo:** Xilinx Vivado Design Suite

---

## 1. Clasificación Taxonómica de la Bibliografía

Los cinco documentos que componen la bibliografía del curso se clasifican en **cuatro pilares pedagógicos complementarios**, organizados de lo abstracto-teórico a lo físico-aplicado:

```
                    ARQUITECTURA DE LA BIBLIOGRAFÍA DEL CURSO
                    
  +-------------------------------------------------------------------------+
  | PILAR 1: FUNDAMENTO TEÓRICO-MATEMÁTICO (Diseño Clásico SSI/MSI)        |
  | Archivo: Diseño digital, 3ra Edición - M. Morris Mano                   |
  | Doc: 01_teoria_diseno_digital_morris_mano.md                            |
  | Alcance: Álgebra booleana, K-maps, bloques combinacionales, latches,   |
  |          flip-flops, análisis/diseño de FSM, contadores, registros.     |
  +------------------------------------+------------------------------------+
                                       |
                                       v
  +-------------------------------------------------------------------------+
  | PILAR 2: ARQUITECTURA DE HARDWARE PROGRAMABLE (Silicio Configurable)   |
  | Archivo: Dispositivos.pdf                                               |
  | Doc: 02_arquitectura_plds_y_fpgas.md                                    |
  | Alcance: Evolución SPLD (PROM, PAL, PLA, GAL), macroceldas OLMC,        |
  |          tecnologías de celda (OTP, Flash, SRAM), CPLDs vs FPGAs.       |
  +------------------------------------+------------------------------------+
                                       |
                                       v
  +-------------------------------------------------------------------------+
  | PILAR 3: LENGUAJE DE DESCRIPCIÓN DE HARDWARE (Modelado y Simulación)    |
  | Archivo: intro_VHDL.pdf (UCM) & Dispositivos.pdf                        |
  | Doc: 03_guia_lenguaje_vhdl.md                                           |
  | Alcance: Sintaxis VHDL estándar IEEE, concurrencia vs procesos, FSMs,   |
  |          metodología ASM (Ruta de Datos + Control), Testbenches.        |
  +------------------------------------+------------------------------------+
                                       |
                                       v
  +-------------------------------------------------------------------------+
  | PILAR 4: INSTRUMENTACIÓN FÍSICA Y TOOLCHAIN (Prácticas en Laboratorio)  |
  | Archivos: nexys4ddr_rm.pdf  &  vivado.docx                              |
  | Docs: 04_referencia_hardware_nexys4_ddr.md                              |
  |       05_tutorial_vivado_flujo_diseno.md                                |
  |       06_entorno_libre_openxc7_linux.md   <-- Alternativa a Vivado      |
  | Alcance: Manual de pines Nexys 4 DDR, display 7-seg multiplexado, VGA,  |
  |          UART, reloj 100MHz, XDC, síntesis y programación con Vivado,   |
  |          y el flujo libre equivalente (GHDL+Yosys+nextpnr) en Linux.    |
  +-------------------------------------------------------------------------+
```

---

## 2. Documentos Generados en esta Carpeta

Haga clic en los enlaces para acceder a las guías sintetizadas y de referencia quasi-transcritas:

| Archivo Generado | Documento Original | Descripción y Utilidad Práctica |
| :--- | :--- | :--- |
| [**`01_teoria_diseno_digital_morris_mano.md`**](./01_teoria_diseno_digital_morris_mano.md) | *Diseño digital, 3ra Edición* (M. Morris Mano, 538 págs.) | Fundamentos teóricos completos: axiomas de Huntington, teoremas booleanos, minimización por mapas de Karnaugh, procedimientos de análisis y diseño combinacional y secuencial, tablas de excitación, diseño de FSMs y catálogo de componentes MSI. |
| [**`02_arquitectura_plds_y_fpgas.md`**](./02_arquitectura_plds_y_fpgas.md) | *Dispositivos.pdf* (Sully, 66 diapositivas) | Guía de hardware programable: matrices AND/OR de SPLDs (PROM, PAL, PLA, GAL), arquitectura de la Macrocelda OLMC, tecnologías de celda (Bipolar, EPROM, Flash, SRAM, Antifusible), comparativa CPLD vs FPGA y modelado de memoria en VHDL. |
| [**`03_guia_lenguaje_vhdl.md`**](./03_guia_lenguaje_vhdl.md) | *intro_VHDL.pdf* (M. Sánchez-Élez, UCM, 76 págs.) | Manual exhaustivo de VHDL: cambio de mentalidad HW vs SW, sentencias concurrentes (`when-else`, `with-select`), procesos secuenciales, contadores, arquitectura canónica de FSMs de 2 procesos, diseño ASM (Datapath + Controlador), testbenches con `assert` y buenas prácticas de síntesis. |
| [**`04_referencia_hardware_nexys4_ddr.md`**](./04_referencia_hardware_nexys4_ddr.md) | *nexys4ddr_rm.pdf* (Digilent, 29 págs.) | Manual de hardware de la tarjeta Nexys 4 DDR: especificaciones del FPGA Artix-7, tablas completas de pines (switches, LEDs, botones, display de 8 dígitos de 7-segmentos multiplexado, reloj de 100 MHz `E3`, VGA, UART) y archivo `.xdc` maestro listo para copiar. |
| [**`05_tutorial_vivado_flujo_diseno.md`**](./05_tutorial_vivado_flujo_diseno.md) | *vivado.docx* | Tutorial paso a paso en Vivado: creación de proyecto, síntesis, implementación, generación de bitstream y programación JTAG de la Nexys 4 DDR. |
| [**`06_entorno_libre_openxc7_linux.md`**](./06_entorno_libre_openxc7_linux.md) | Complemento de *vivado.docx* | Alternativa libre a Vivado: instalación de openXC7 (GHDL, Yosys, nextpnr-xilinx, openFPGALoader, GTKWave) con un script, flujo de `make`, adaptación del XDC de Digilent a nextpnr, estructura de prácticas y resolución de problemas. |
| [**`07_simulacion_de_practicas.md`**](./07_simulacion_de_practicas.md) | Complemento de `03` y `06` | Guía del arnés de simulación: comandos `make test`, escritura de testbenches con `tb_utils.vhd`, lectura de ondas VCD, errores típicos y prácticas disponibles. |
| [**`08_proyecto_decodificador_bcd_7_segmentos.md`**](./08_proyecto_decodificador_bcd_7_segmentos.md) | `project/context1.txt`, `project/context2.txt` y esquemáticos generados | Entrega del proyecto: decodificador BCD → 7 segmentos con 74LS + ESP32. Estado, artefactos, netlist resumida, verificación de los 10 dígitos, regeneración de diagramas y lista de trabajo pendiente para quien continúe. |
| [**`project/assembling-guide.md`**](../project/assembling-guide.md) | Mapa físico y netlist del proyecto | **Guía de armado progresiva en 7 pasos** (colocar componentes → alimentación → BCD → lógica → OR → display → divisores/ESP32), con los diagramas [`project/pasos/`](../project/pasos/), la convención de símbolos (nodo vs cruce) y la tabla de pines del display. |

---

## 3. Matriz de Consulta Rápida para Prácticas y Trabajos

Utilice esta tabla para saber exactamente a qué documento acudir según la actividad a desarrollar:

| Actividad o Requisito de la Práctica | Documento de Consulta Principal | Sección Recomendada |
| :--- | :--- | :--- |
| **Demostración de teoremas o minimización de funciones booleanas** | [`01_teoria_diseno_digital_morris_mano.md`](./01_teoria_diseno_digital_morris_mano.md) | Secciones 2.3 (Teoremas) y 3.1 (K-Maps) |
| **Prácticas en protoboard con circuitos TTL (7400, 7408, 7432, etc.)** | [`01_teoria_diseno_digital_morris_mano.md`](./01_teoria_diseno_digital_morris_mano.md) | Secciones 2.5 (Universalidad NAND/NOR) y 6.2 (Parámetros eléctricos) |
| **Preguntas teóricas sobre arquitectura interna de PAL, PLA, GAL, CPLD o FPGA** | [`02_arquitectura_plds_y_fpgas.md`](./02_arquitectura_plds_y_fpgas.md) | Secciones 2.2 (Comparativa SPLD), 4 (OLMC) y 5 (CPLD vs FPGA) |
| **Escribir código VHDL para circuitos combinacionales simples (decodificador, multiplexor)** | [`03_guia_lenguaje_vhdl.md`](./03_guia_lenguaje_vhdl.md) | Secciones 4 (`when-else`, `with-select`) y 5.4 (Evitar latches) |
| **Diseñar un contador, registro de desplazamiento o divisor de frecuencia en VHDL** | [`03_guia_lenguaje_vhdl.md`](./03_guia_lenguaje_vhdl.md) | Sección 6 (Flip-Flops y Contadores Síncronos) |
| **Implementar una Máquina de Estados Finitas (FSM Moore/Mealy) o proyecto tipo ASM** | [`03_guia_lenguaje_vhdl.md`](./03_guia_lenguaje_vhdl.md) | Secciones 7 (FSM Canónica de 2 Procesos) y 8 (Metodología ASM) |
| **Simular un diseño y verificar su funcionamiento con un Testbench** | [`03_guia_lenguaje_vhdl.md`](./03_guia_lenguaje_vhdl.md) | Sección 10 (Plantilla de Testbench con aserciones) |
| **Buscar el número de pin de switches, LEDs, botones o el oscilador de 100 MHz** | [`04_referencia_hardware_nexys4_ddr.md`](./04_referencia_hardware_nexys4_ddr.md) | Secciones 4 (Reloj), 5 (GPIO) y 8 (Plantilla XDC) |
| **Controlar el display de 8 dígitos de 7 segmentos de la tarjeta** | [`04_referencia_hardware_nexys4_ddr.md`](./04_referencia_hardware_nexys4_ddr.md) | Sección 6 (Multiplexación temporal y polaridad ánodo/cátodo) |
| **Crear el proyecto en Vivado, compilar y programar la tarjeta por USB** | [`05_tutorial_vivado_flujo_diseno.md`](./05_tutorial_vivado_flujo_diseno.md) | Secciones 3 (Pasos 1 al 32) y 4 (Resolución de errores) |
| **Continuar el proyecto del display de 7 segmentos (74LS + ESP32)** | [`08_proyecto_decodificador_bcd_7_segmentos.md`](./08_proyecto_decodificador_bcd_7_segmentos.md) | Secciones 2 y 7 (estado y trabajo pendiente) |
| **Armar el protoboard del proyecto paso a paso** | [`project/assembling-guide.md`](../project/assembling-guide.md) | Secuencia de 7 pasos y convención de símbolos |

---

## 3b. Matriz de Prácticas Implementadas

Las prácticas con simulación funcionando están en [`practicas/`](../practicas/).
Cada una tiene su `README.md`, su testbench y su `practica.json`.

| Práctica | Tema | Consultar | Prueba en web |
| --- | --- | --- | --- |
| [`p01_compuertas`](../practicas/p01_compuertas/README.md) | Compuertas básicas | Pilar 1 y 3 | sí |
| [`p02_formas_canonicas`](../practicas/p02_formas_canonicas/README.md) | Minitérminos y K-map | Pilar 1 y 3 | sí |
| [`p03_sumador`](../practicas/p03_sumador/README.md) | Sumador ripple-carry | Pilar 1 y 3 | sí |
| [`p04_comparador`](../practicas/p04_comparador/README.md) | Comparador de magnitud | Pilar 1 y 3 | sí |
| [`p05_decodificador`](../practicas/p05_decodificador/README.md) | Decodificador 3:8 | Pilar 1 y 3 | sí |
| [`p06_multiplexor`](../practicas/p06_multiplexor/README.md) | MUX combinacional | Pilar 1 y 3 | sí |
| [`p07_flipflops`](../practicas/p07_flipflops/README.md) | Biestables D/JK/T | Pilar 1 y 3 | sí |
| [`p08_registros_contadores`](../practicas/p08_registros_contadores/README.md) | Registros y contadores | Pilar 1 y 3 | sí |
| [`p09_fsm`](../practicas/p09_fsm/README.md) | FSM Moore/Mealy | Pilar 1 y 3 | sí |
| [`ejemplo_contador`](../practicas/ejemplo_contador/README.md) | Contador BCD + display | Pilar 1, 3 y 4 | sí |

Para simularlas todas: `make test`. Guía completa en
[`07_simulacion_de_practicas.md`](./07_simulacion_de_practicas.md).

---

## 4. Hoja de Ruta Sugerida para el Curso

1. **Etapa 1: Álgebra Booleana y Compuertas Físicas (SSI/MSI)**
   * Dominar postulados, teoremas y reducción mediante mapas de Karnaugh.
   * Realizar prácticas en protoboard con circuitos integrados TTL (serie 74xx).
2. **Etapa 2: Transición a Lógica Programable y VHDL Básico**
   * Comprender cómo las compuertas se mapean en matrices programables (SPLDs) y LUTs (FPGAs).
   * Aprender la sintaxis básica de entidades, arquitecturas y sentencias concurrentes en VHDL.
3. **Etapa 3: Lógica Secuencial y Flujo Vivado**
   * Implementar biestables, registros y contadores.
   * Dominar el entorno Vivado: síntesis, archivo `.xdc` y programación JTAG en la Nexys 4 DDR.
4. **Etapa 4: Máquinas de Estados y Proyectos Complejos**
   * Modelar controladores FSM (Moore/Mealy) y arquitectura Datapath/Controlador (ASM).
   * Integrar periféricos avanzados: multiplexación de displays de 7 segmentos, puertos VGA, UART o sensores.
