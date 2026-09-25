# Referencia Técnica de Hardware: Tarjeta Digilent Nexys 4 DDR
**Fuente Principal:** *Nexys4 DDR™ FPGA Board Reference Manual* (Norman MacDonald, Digilent Inc.)  
**Clasificación:** Pilar 4 — Plataforma Hardware de Laboratorio: Arquitectura, Periféricos y Restricciones Físicas (XDC)

---

## 1. Visión General de la Plataforma

La tarjeta **Nexys 4 DDR** (revisión C) de Digilent es una plataforma de desarrollo basada en la FPGA **Xilinx Artix-7 (XC7A100T-1CSG324C)**. Está optimizada para implementar desde circuitos combinacionales y secuenciales elementales hasta procesadores embebidos complejos de 32 bits (como MicroBlaze o RISC-V).

```
                      TARJETA DIGILENT NEXYS 4 DDR
+-------------------------------------------------------------------------+
| [J13] Alimentación Externa 5V         [J6] Conector Micro-USB JTAG/UART |
| [SW16] Switch Encendido               [JP3] Jumper Fuente (USB/WALL)    |
|                                                                         |
|  [VGA 12-bit]      [Ethernet PHY]    [Micrófono PDM]   [Audio PWM Jack] |
|                                                                         |
|                           +-------------------+                         |
|                           |   XILINX ARTIX-7  |                         |
|                           |  XC7A100T-CSG324  |                         |
|                           +-------------------+                         |
|                                                                         |
|  [Display 8 Dígitos 7 Segmentos]             [Pulsadores BTN: U/D/L/R/C]|
|  (Ánodos AN0-AN7, Cátodos CA-CG, DP)         [CPU Reset (Activo Bajo)]  |
|                                                                         |
|  [16 LEDs LD0..LD15]   [2 LEDs RGB LD16-17]                             |
|  [16 Switches SW0..SW15]                                                |
|                                                                         |
|  [Pmod JA]       [Pmod JB]       [Pmod JC]       [Pmod JD]      [JXADC] |
+-------------------------------------------------------------------------+
```

### 1.1 Especificaciones del Chip FPGA (Artix-7 XC7A100T)
* **Slices de Lógica:** 15,850 slices. Cada slice integra 4 LUTs de 6 entradas y 8 Flip-Flops.
  * **LUTs totales:** 63,400 Look-Up Tables de 6 entradas.
  * **Flip-Flops totales:** 126,800 biestables síncronos.
* **Memoria Embebida (Block RAM):** 4,860 Kbits de memoria SRAM rápida (135 bloques de 36 Kb, direccionables como 270 bloques independientes de 18 Kb).
* **Módulos de Gestión de Reloj (CMT):** 6 Clock Management Tiles, cada uno con un lazo de enganche de fase (**PLL**) y un gestor de reloj en modo mixto (**MMCM**).
* **Slices DSP (DSP48E1):** 240 unidades aritméticas con multiplicadores de $25 \times 18$ bits y acumuladores de 48 bits.
* **Convertidor A/D Embebido (XADC):** ADC interno de 12 bits, 1 MSPS, de doble canal.
* **Frecuencias de Operación:** Relojes internos capaces de superar los 450 MHz.

---

## 2. Alimentación, Encendido y Protección Eléctrica

### 2.1 Fuentes de Poder y Selección de Jumpers
La tarjeta puede energizarse desde tres fuentes distintas mediante el jumper **`JP3`**:
1. **Alimentación por USB (Modo habitual de laboratorio):** Jumper `JP3` en la posición **USB**. Recibe energía a través del puerto micro-USB J6. La placa consume en reposo ~400 mA.
2. **Fuente Externa (Modo Wall):** Jumper `JP3` en **WALL**. Se conecta una fuente regulada de 4.5V a 5.5V DC (mínimo 1A, 5W) en el jack coaxial de 2.1 mm `J13` (centro positivo). Indispensable si se conectan pantallas VGA complejas, múltiples Pmods de potencia o controladores USB host.
3. **Batería Externa:** Jumper en `J12` (rango permitido: 3.6V a 5.5V DC).

### 2.2 Control y Monitoreo de Potencia
* **Interruptor de Encendido (`SW16`):** Controla los habilitadores de todos los reguladores integrados.
* **LED Indicador de Alimentación (`LD22 - Power Good`):** Se enciende en verde cuando los rieles de 3.3V, 1.8V y 1.0V están estabilizados.
* **Protección:** Fusible cerámico de 3.5A (`R287`) y diodo Zener de protección contra sobretensión de 5V (`D16`).

---

## 3. Modos de Configuración y Grabado de la FPGA

La FPGA almacena su diseño en celdas SRAM volátiles. La configuración se transfiere mediante uno de los siguientes medios, seleccionados por los jumpers `JP1` y `JP2`:

1. **JTAG (Modo estándar de prácticas con Vivado):**
   * Se programa directamente desde la PC a través del cable micro-USB (`J6`).
   * No requiere modificar jumpers (JTAG tiene prioridad absoluta sobre cualquier otro modo).
2. **Memoria Quad-SPI Flash (16 MiB Spansion S25FL128S):**
   * Configuración permanente no volátil. Al encender la placa, el FPGA lee automáticamente el bitstream en cuestión de milisegundos.
3. **MicroSD (Ranura `J1`) y USB Flash Drive (Puerto `J5`):** Carga autónoma de archivos `.bit`.
4. **Controles de Configuración:**
   * **Botón `PROG`:** Reinicia la FPGA y borra la memoria SRAM de configuración forzando una recarga inmediata.
   * **LED `DONE` (Amarillo):** Se enciende cuando la FPGA se configuró satisfactoriamente y el circuito entra en operación.

---

## 4. Sistema de Reloj (Clock Oscillator)

* **Oscilador de 100 MHz:** Cristal oscilador integrado en placa conectado directamente al pin **`E3`** del FPGA.
* **Características:**
  * Pin `E3` pertenece a la categoría **MRCC (Multi-Region Clock Capable)** en el Banco de I/O 35.
  * Permite alimentar árboles globales de reloj (`BUFG`) o ser multiplicado/dividido mediante primitivas `PLLE2_BASE` o `MMCME2_ADV` para obtener relojes derivados (e.g., 25.175 MHz para VGA o 1 kHz para el display multiplexado).

---

## 5. Periféricos Básicos de Entrada / Salida (GPIO)

### 5.1 Interruptores Deslizantes (Slide Switches `SW0` a `SW15`)
* Generan un nivel lógico alto (**3.3V / `'1'`**) cuando están en la posición superior (hacia el interior de la tarjeta) y nivel bajo (**0V / `'0'`**) en la posición inferior.

| Switch | Pin FPGA | Banco | Switch | Pin FPGA | Banco |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **SW0** | `J15` | 14 | **SW8** | `T8` | 34 |
| **SW1** | `L16` | 14 | **SW9** | `U8` | 34 |
| **SW2** | `M13` | 14 | **SW10** | `R16` | 14 |
| **SW3** | `R15` | 14 | **SW11** | `T13` | 14 |
| **SW4** | `R17` | 14 | **SW12** | `H6` | 35 |
| **SW5** | `T18` | 14 | **SW13** | `U12` | 14 |
| **SW6** | `U18` | 14 | **SW14** | `U11` | 14 |
| **SW7** | `R13` | 14 | **SW15** | `V10` | 14 |

### 5.2 LEDs Individuales de Usuario (`LD0` a `LD15`)
* Se encienden cuando la FPGA coloca un nivel lógico alto (**`'1'` / 3.3V**) en el pin respectivo.

| LED | Pin FPGA | Banco | LED | Pin FPGA | Banco |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **LD0** | `H17` | 14 | **LD8** | `V16` | 14 |
| **LD1** | `K15` | 14 | **LD9** | `T15` | 14 |
| **LD2** | `J13` | 14 | **LD10** | `U14` | 14 |
| **LD3** | `N14` | 14 | **LD11** | `T16` | 14 |
| **LD4** | `R18` | 14 | **LD12** | `V15` | 14 |
| **LD5** | `V17` | 14 | **LD13** | `V14` | 14 |
| **LD6** | `U17` | 14 | **LD14** | `V12` | 14 |
| **LD7** | `U16` | 14 | **LD15** | `V11` | 14 |

### 5.3 Pulsadores de Usuario (Pushbuttons)
* **Pulsadores Normales (Momentáneos):** Conectados con resistencias *pull-down*. Generan un nivel lógico alto (**`'1'` / 3.3V**) únicamente mientras se mantienen presionados.
* **Pulsador CPU RESET:** Conectado con resistencia *pull-up*. **¡Activo en bajo!** Genera un **`'0'`** lógico al presionarse y permanece en **`'1'`** en reposo.

| Botón | Nombre Físico | Pin FPGA | Polaridad Activa |
| :--- | :--- | :---: | :---: |
| **BTNC** | Botón Central | `N17` | Alto (`'1'`) |
| **BTNU** | Botón Superior (Up) | `M18` | Alto (`'1'`) |
| **BTNL** | Botón Izquierdo (Left) | `P17` | Alto (`'1'`) |
| **BTNR** | Botón Derecho (Right) | `M17` | Alto (`'1'`) |
| **BTND** | Botón Inferior (Down) | `P18` | Alto (`'1'`) |
| **CPU_RESETN** | Reset Rojo dedicado | `C12` | **Bajo (`'0'`)** |

### 5.4 LEDs RGB Tricolor (`LD16` y `LD17`)
* Cada color se excita independientemente en nivel alto (`'1'`). Para mezclar gamas de color completas y atenuar la luminosidad, se recomienda implementar un modulador por ancho de pulso (**PWM**) en VHDL.

| LED RGB | Color Rojo (Red) | Color Verde (Green) | Color Azul (Blue) |
| :---: | :---: | :---: | :---: |
| **LD16** | `N15` | `M16` | `R12` |
| **LD17** | `N16` | `R11` | `G14` |

---

## 6. Display de 7 Segmentos Multiplexado de 8 Dígitos

La tarjeta incorpora un display modular de 8 dígitos de 7 segmentos con punto decimal, agrupado en dos bloques de 4 dígitos.

```
       --- A ---
      |         |
      F         B
      |         |
       --- G ---
      |         |
      E         C
      |         |
       --- D ---   (.) DP
```

### 6.1 Topología Circuital: Ánodo Común Multiplexado
* **Cátodos Compartidos (`CA` a `CG`, `DP`):** Los cátodos de los 8 dígitos están físicamente conectados en paralelo entre sí.
* **Ánodos Dedicados (`AN0` a `AN7`):** Cada dígito posee una terminal de ánodo común manejada a través de un transistor PNP inversor.
* **Polaridad de Control en el FPGA:**
  * **Ánodos (`AN`):** **Activos en BAJO (`'0'`)**. Colocar un `'0'` en `AN0` energiza el dígito 0; un `'1'` lo apaga.
  * **Cátodos (`CA..CG, DP`):** **Activos en BAJO (`'0'`)**. Colocar un `'0'` permite la conducción de corriente para encender el segmento.

### 6.2 Tabla de Pines del Display

| Señal | Función | Pin FPGA | Señal | Función | Pin FPGA |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **CA** | Cátodo Segmento A | `T10` | **AN0** | Ánodo Dígito 0 (Extremo der.) | `J17` |
| **CB** | Cátodo Segmento B | `R10` | **AN1** | Ánodo Dígito 1 | `J18` |
| **CC** | Cátodo Segmento C | `K16` | **AN2** | Ánodo Dígito 2 | `T9` |
| **CD** | Cátodo Segmento D | `K13` | **AN3** | Ánodo Dígito 3 | `J14` |
| **CE** | Cátodo Segmento E | `P15` | **AN4** | Ánodo Dígito 4 | `P14` |
| **CF** | Cátodo Segmento F | `T11` | **AN5** | Ánodo Dígito 5 | `T14` |
| **CG** | Cátodo Segmento G | `L18` | **AN6** | Ánodo Dígito 6 | `K2` |
| **DP** | Cátodo Punto Decimal | `H15` | **AN7** | Ánodo Dígito 7 (Extremo izq.) | `U13` |

### 6.3 Metodología de Multiplexación Temporal por Barrido
Para mostrar 8 dígitos diferentes sin cruzamiento de señales:
1. Se activa el ánodo `AN0 = '0'` y se aplican en los cátodos los segmentos del dígito 0 durante $1\text{ ms}$ a $2\text{ ms}$.
2. Se apaga `AN0 = '1'`, se activa `AN1 = '0'` y se aplican los segmentos del dígito 1 durante $1\text{ ms}$ a $2\text{ ms}$.
3. Se repite cíclicamente para los 8 dígitos ($AN0 \to AN7 \to AN0$).
4. Frecuencia de barrido global: Entre **500 Hz y 2 kHz** para que la persistencia retiniana del ojo humano perciba todos los dígitos iluminados continuamente sin parpadeo perceptible.

---

## 7. Periféricos Avanzados de Interconexión

### 7.1 Puerto de Video VGA (12 bits, 4096 Colores)
El conector hembra VGA DB15 utiliza redes resistivas tipo DAC de 4 bits por canal para generar 16 niveles de tensión en rojo, verde y azul:
* **Rojo (Red):** `A3` (R0, LSB), `B4` (R1), `C5` (R2), `A4` (R3, MSB)
* **Verde (Green):** `C6` (G0, LSB), `A5` (G1), `B6` (G2), `A6` (G3, MSB)
* **Azul (Blue):** `B7` (B0, LSB), `C7` (B1), `D7` (B2), `D8` (B3, MSB)
* **Sincronismo Horizontal (`HSYNC`):** Pin `B11`
* **Sincronismo Vertical (`VSYNC`):** Pin `B12`
* *Norma VESA 640x480 @ 60 Hz:* Requiere un pixel clock de **25.175 MHz** (obtenible dividiendo el oscilador de 100 MHz entre 4 con PLL).

### 7.2 Puerto USB-UART Bridge (FT2232HQ)
Permite la comunicación serial bidireccional RS-232 con cualquier emulador de terminal en la PC (PuTTY, TeraTerm, minicom) a través del mismo cable micro-USB:
* **`UART_TXD_IN` (RX del FPGA / TX de la PC):** Pin **`C4`**
* **`UART_RXD_OUT` (TX del FPGA / RX de la PC):** Pin **`D4`**
* **Control de Flujo:** RTS (Pin `D3`), CTS (Pin `E5`).

### 7.3 Sensores y Puertos Pmod
* **Sensor de Temperatura (ADT7420 I2C):** SCL = `C14`, SDA = `C15`, INT = `D14`, CT = `B14`.
* **Acelerómetro Triaxial (ADXL362 SPI):** SCLK = `F15`, MOSI = `H14`, MISO = `G15`, CS = `C15`.
* **Micrófono Digital PDM:** Clock = `J5`, Data = `H5`, L/R = `F5`.
* **Audio PWM Monoaural:** Salida PWM = `A11`, Shutdown = `D12`.
* **Conectores de Expansión Pmod (12 pines estándar):**
  * `JA`: C17, D18, E18, G17, D17, E17, F18, G18
  * `JB`: D14, F16, G16, H14, E16, F13, G13, H16
  * `JC`: K1, F6, J2, G6, E7, J3, J4, E6
  * `JD`: H4, H1, G1, G3, H2, G4, G2, F3

---

## 8. Plantilla Maestra de Restricciones Físicas (XDC)

A continuación se proporciona un archivo `.xdc` completo y listo para copiar en proyectos de Vivado para las prácticas habituales:

```xdc
## ====================================================================
## Nexys 4 DDR Master Constraints File (Vivado XDC)
## Target Board: Digilent Nexys 4 DDR (XC7A100T-1CSG324C)
## ====================================================================

## --------------------------------------------------------------------
## Reloj del Sistema (100 MHz Oscillator)
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN E3    IOSTANDARD LVCMOS33 } [get_ports { clk }];
create_clock -add -name sys_clk_pin -period 10.00 -waveform {0 5} [get_ports { clk }];

## --------------------------------------------------------------------
## Interruptores Deslizantes (Switches)
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN J15   IOSTANDARD LVCMOS33 } [get_ports { sw[0] }];
set_property -dict { PACKAGE_PIN L16   IOSTANDARD LVCMOS33 } [get_ports { sw[1] }];
set_property -dict { PACKAGE_PIN M13   IOSTANDARD LVCMOS33 } [get_ports { sw[2] }];
set_property -dict { PACKAGE_PIN R15   IOSTANDARD LVCMOS33 } [get_ports { sw[3] }];
set_property -dict { PACKAGE_PIN R17   IOSTANDARD LVCMOS33 } [get_ports { sw[4] }];
set_property -dict { PACKAGE_PIN T18   IOSTANDARD LVCMOS33 } [get_ports { sw[5] }];
set_property -dict { PACKAGE_PIN U18   IOSTANDARD LVCMOS33 } [get_ports { sw[6] }];
set_property -dict { PACKAGE_PIN R13   IOSTANDARD LVCMOS33 } [get_ports { sw[7] }];
set_property -dict { PACKAGE_PIN T8    IOSTANDARD LVCMOS18 } [get_ports { sw[8] }];
set_property -dict { PACKAGE_PIN U8    IOSTANDARD LVCMOS18 } [get_ports { sw[9] }];
set_property -dict { PACKAGE_PIN R16   IOSTANDARD LVCMOS33 } [get_ports { sw[10] }];
set_property -dict { PACKAGE_PIN T13   IOSTANDARD LVCMOS33 } [get_ports { sw[11] }];
set_property -dict { PACKAGE_PIN H6    IOSTANDARD LVCMOS33 } [get_ports { sw[12] }];
set_property -dict { PACKAGE_PIN U12   IOSTANDARD LVCMOS33 } [get_ports { sw[13] }];
set_property -dict { PACKAGE_PIN U11   IOSTANDARD LVCMOS33 } [get_ports { sw[14] }];
set_property -dict { PACKAGE_PIN V10   IOSTANDARD LVCMOS33 } [get_ports { sw[15] }];

## --------------------------------------------------------------------
## LEDs de Usuario
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN H17   IOSTANDARD LVCMOS33 } [get_ports { led[0] }];
set_property -dict { PACKAGE_PIN K15   IOSTANDARD LVCMOS33 } [get_ports { led[1] }];
set_property -dict { PACKAGE_PIN J13   IOSTANDARD LVCMOS33 } [get_ports { led[2] }];
set_property -dict { PACKAGE_PIN N14   IOSTANDARD LVCMOS33 } [get_ports { led[3] }];
set_property -dict { PACKAGE_PIN R18   IOSTANDARD LVCMOS33 } [get_ports { led[4] }];
set_property -dict { PACKAGE_PIN V17   IOSTANDARD LVCMOS33 } [get_ports { led[5] }];
set_property -dict { PACKAGE_PIN U17   IOSTANDARD LVCMOS33 } [get_ports { led[6] }];
set_property -dict { PACKAGE_PIN U16   IOSTANDARD LVCMOS33 } [get_ports { led[7] }];
set_property -dict { PACKAGE_PIN V16   IOSTANDARD LVCMOS33 } [get_ports { led[8] }];
set_property -dict { PACKAGE_PIN T15   IOSTANDARD LVCMOS33 } [get_ports { led[9] }];
set_property -dict { PACKAGE_PIN U14   IOSTANDARD LVCMOS33 } [get_ports { led[10] }];
set_property -dict { PACKAGE_PIN T16   IOSTANDARD LVCMOS33 } [get_ports { led[11] }];
set_property -dict { PACKAGE_PIN V15   IOSTANDARD LVCMOS33 } [get_ports { led[12] }];
set_property -dict { PACKAGE_PIN V14   IOSTANDARD LVCMOS33 } [get_ports { led[13] }];
set_property -dict { PACKAGE_PIN V12   IOSTANDARD LVCMOS33 } [get_ports { led[14] }];
set_property -dict { PACKAGE_PIN V11   IOSTANDARD LVCMOS33 } [get_ports { led[15] }];

## --------------------------------------------------------------------
## Pulsadores (Pushbuttons)
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN C12   IOSTANDARD LVCMOS33 } [get_ports { reset_n }]; # Activo Bajo
set_property -dict { PACKAGE_PIN N17   IOSTANDARD LVCMOS33 } [get_ports { btnc }];
set_property -dict { PACKAGE_PIN M18   IOSTANDARD LVCMOS33 } [get_ports { btnu }];
set_property -dict { PACKAGE_PIN P17   IOSTANDARD LVCMOS33 } [get_ports { btnl }];
set_property -dict { PACKAGE_PIN M17   IOSTANDARD LVCMOS33 } [get_ports { btnr }];
set_property -dict { PACKAGE_PIN P18   IOSTANDARD LVCMOS33 } [get_ports { btnd }];

## --------------------------------------------------------------------
## Display de 7 Segmentos: Cátodos (Activos en Bajo)
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN T10   IOSTANDARD LVCMOS33 } [get_ports { seg[0] }]; # CA
set_property -dict { PACKAGE_PIN R10   IOSTANDARD LVCMOS33 } [get_ports { seg[1] }]; # CB
set_property -dict { PACKAGE_PIN K16   IOSTANDARD LVCMOS33 } [get_ports { seg[2] }]; # CC
set_property -dict { PACKAGE_PIN K13   IOSTANDARD LVCMOS33 } [get_ports { seg[3] }]; # CD
set_property -dict { PACKAGE_PIN P15   IOSTANDARD LVCMOS33 } [get_ports { seg[4] }]; # CE
set_property -dict { PACKAGE_PIN T11   IOSTANDARD LVCMOS33 } [get_ports { seg[5] }]; # CF
set_property -dict { PACKAGE_PIN L18   IOSTANDARD LVCMOS33 } [get_ports { seg[6] }]; # CG
set_property -dict { PACKAGE_PIN H15   IOSTANDARD LVCMOS33 } [get_ports { dp }];     # Punto Decimal

## --------------------------------------------------------------------
## Display de 7 Segmentos: Ánodos (Activos en Bajo)
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN J17   IOSTANDARD LVCMOS33 } [get_ports { an[0] }];
set_property -dict { PACKAGE_PIN J18   IOSTANDARD LVCMOS33 } [get_ports { an[1] }];
set_property -dict { PACKAGE_PIN T9    IOSTANDARD LVCMOS33 } [get_ports { an[2] }];
set_property -dict { PACKAGE_PIN J14   IOSTANDARD LVCMOS33 } [get_ports { an[3] }];
set_property -dict { PACKAGE_PIN P14   IOSTANDARD LVCMOS33 } [get_ports { an[4] }];
set_property -dict { PACKAGE_PIN T14   IOSTANDARD LVCMOS33 } [get_ports { an[5] }];
set_property -dict { PACKAGE_PIN K2    IOSTANDARD LVCMOS33 } [get_ports { an[6] }];
set_property -dict { PACKAGE_PIN U13   IOSTANDARD LVCMOS33 } [get_ports { an[7] }];

## --------------------------------------------------------------------
## Puerto USB-UART
## --------------------------------------------------------------------
set_property -dict { PACKAGE_PIN C4    IOSTANDARD LVCMOS33 } [get_ports { uart_rx_in }];
set_property -dict { PACKAGE_PIN D4    IOSTANDARD LVCMOS33 } [get_ports { uart_tx_out }];
```
