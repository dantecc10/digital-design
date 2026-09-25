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
  | Alcance: Manual de pines Nexys 4 DDR, display 7-seg multiplexado, VGA,  |
  |          UART, reloj 100MHz, XDC, síntesis y programación con Vivado.   |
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
| [**`05_tutorial_vivado_flujo_diseno.md`**](./05_tutorial_vivado_flujo_diseno.md) | *vivado.docx* (74 pasos prácticos) | Guía paso a paso del flujo de trabajo en Xilinx Vivado: creación de proyecto RTL, edición de código VHDL, asignación de restricciones físicas (I/O Ports / XDC), síntesis, implementación, generación de bitstream `.bit` y programación por JTAG con resolución de errores comunes. |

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
