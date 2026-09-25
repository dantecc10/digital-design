# Arquitectura de Dispositivos Lógicos Programables (PLD y FPGA)
**Fuente Principal:** *Dispositivos.pdf*  
**Clasificación:** Pilar 2 — Hardware Programable: Arquitecturas Internas, Macroceldas y Tecnologías de Silicio

---

## 1. Evolución y Clasificación de Circuitos Digitales

En el diseño digital, la implementación de funciones booleanas transitó desde componentes discretos de función fija (circuitos integrados SSI y MSI como la familia TTL 7400) hacia circuitos integrados configurables por software:

```
                      +---------------------------------------+
                      | Dispositivos Lógicos                  |
                      +-------------------+-------------------+
                                          |
        +---------------------------------+---------------------------------+
        |                                                                   |
+-------v-------+                                                   +-------v-------+
| Función Fija  |                                                   | Programables  |
| (SSI/MSI TTL) |                                                   | (PLDs / FPGAs)|
+---------------+                                                   +-------+-------+
                                                                            |
            +---------------------------+-----------------------------------+
            |                           |                                   |
    +-------v-------+           +-------v-------+                   +-------v-------+
    | SPLD          |           | CPLD          |                   | FPGA          |
    | (Simples)     |           | (Complejos)   |                   | (Matrices)    |
    | PROM, PAL,    |           | Bloques SPLD  |                   | Celdas LUTs,  |
    | PLA, GAL      |           | + Matriz Int. |                   | CLBs + SRAM   |
    +---------------+           +---------------+                   +---------------+
```

### 1.1 Taxonomía General
1. **SPLD (Simple Programmable Logic Device):** Dispositivos monolíticos que integran un bloque lógico configurable con matrices AND-OR y un número reducido de macroceldas (típicamente hasta 22 o 32). Incluyen PROM, PAL, PLA y GAL.
2. **CPLD (Complex Programmable Logic Device):** Integran múltiples bloques funcionales tipo SPLD interconectados mediante una **Matriz de Interconexión Global (GIM)**. Retardo predecible y no volátiles.
3. **FPGA (Field-Programmable Gate Array):** Estructura matricial basada en arreglos bidimensionales de **Bloques Lógicos Configurables (CLB)** que contienen tablas de búsqueda (**LUTs**), registros y bancos de memoria distribuidos, unidos por canales de enrutamiento segmentados.
4. **ASIC (Application-Specific Integrated Circuit):** Circuitos integrados fabricados a medida en fundición de silicio para una tarea específica. Costo no recurrente (NRE) muy alto, pero rendimiento óptimo y menor costo unitario a escala masiva.

---

## 2. Arquitectura Interna de SPLDs

Los SPLDs se estructuran internamente a partir de dos planos o matrices de conmutación: una **matriz AND** (que genera los términos producto o minitérminos) y una **matriz OR** (que efectúa la suma booleana de los productos para producir salidas en formato Suma de Productos - SOP).

```
Entradas (X) ------> [ Matriz AND ] ----(Términos Producto)----> [ Matriz OR ] ------> Salidas (F)
```

### 2.1 Simbología Estándar de Matrices Lógicas
* **Punto sólido ($\bullet$):** Conexión permanente cableada por el fabricante (matriz fija).
* **Aspa ($\times$):** Conexión programable por el diseñador (matriz programable).
* **Sin símbolo (Cruce libre):** No existe conexión eléctrica entre la línea horizontal y vertical.

### 2.2 Comparativa de Arquitecturas SPLD

| Dispositivo | Matriz AND | Matriz OR | Características Principales |
| :--- | :--- | :--- | :--- |
| **PROM** *(Programmable Read Only Memory)* | **Fija** (Decodificador completo de $n$ a $2^n$) | **Programable** | Genera todos los minitérminos posibles. Se programa seleccionando qué minitérminos suman cada salida. No posee macroceldas ni registros secuenciales. |
| **PAL** *(Programmable Array Logic)* | **Programable** | **Fija** | Cada compuerta OR tiene asignado un número fijo y predeterminado de términos producto AND (e.g., 8 productos por salida). Gran velocidad y menor complejidad circuital. |
| **PLA / FPLA** *(Programmable Logic Array)* | **Programable** | **Programable** | Máxima flexibilidad lógica. Cualquier término producto de la matriz AND puede ser compartido por múltiples compuertas OR de salida. Mayor retardo de propagación debido a las dos matrices programables. |
| **GAL** *(Generic Array Logic)* | **Programable** | **Fija** | Evolución directa de la PAL (fabricada por Lattice y otros). Utiliza tecnología de celda **EEPROM** (borrable y reprogramable) e incorpora la **Macrocelda Lógica de Salida (OLMC)**. |

---

## 3. Tecnologías de Fabricación y Celdas de Almacenamiento

La forma en que se fija la configuración en el silicio determina si el dispositivo es programable una sola vez (**OTP**), borrable, o reprogramable en caliente:

### 3.1 Tecnologías No Volátiles
1. **Fusible Bipolar (Fuse Link):**
   * *Mecanismo:* Pequeños enlaces conductores de nichrome o tungsteno de baja resistencia que se destruyen térmicamente aplicando pulsos de alta corriente.
   * *Propiedad:* **OTP (One-Time Programmable)**. Una vez fundido el fusible, la programación es irreversible.
2. **Antifusible (Antifuse):**
   * *Mecanismo:* Dos capas conductoras separadas por una capa aislante dieléctrica ultra-delgada. Al aplicar un alto voltaje de programación, el aislante se rompe químicamente formando una conexión conductora permanente de baja resistencia.
   * *Propiedad:* No volátil, OTP, tamaño de celda diminuto y extremadamente inmune a radiación ionizante (uso aeroespacial y de defensa).
3. **UVPROM / EPROM:**
   * *Mecanismo:* Transistores con compuerta flotante (FAMOS). La carga queda atrapada en la compuerta aislada mediante inyección de electrones calientes.
   * *Borrado:* Requiere exponer el chip durante 15 a 30 minutos a radiación de luz ultravioleta (longitud de onda ~254 nm) a través de una ventana de cuarzo transparente en el encapsulado.
4. **EEPROM (Electrically Erasable PROM):**
   * *Mecanismo:* Transistores MNOS o de compuerta flotante con óxido de túnel muy delgado (efecto Fowler-Nordheim).
   * *Borrado:* 100% eléctrico a nivel de byte o palabra. Permite miles de ciclos de reprogramación en zócalo o circuito.
5. **Flash:**
   * *Mecanismo:* Variante avanzada de EEPROM que permite borrado eléctrico masivo por bloques o sectores.
   * *Propiedad:* Gran densidad de integración, alta velocidad de lectura, no volátil.

### 3.2 Tecnología Volátil: Celdas SRAM (Estándar en FPGAs modernas)
* **Principio:** Cada punto de interconexión o bit de tabla de búsqueda (LUT) está controlado por un cerrojo estático de memoria RAM (latch biestable CMOS de 6 transistores).
* **Ventajas:**
  * Velocidad de reprogramación ilimitada y casi instantánea.
  * Utiliza procesos de manufactura CMOS estándar de alta densidad y bajo costo.
  * Reconfiguración dinámica en el sistema (*In-System Programming* - ISP).
* **Desventaja Fundamental:** **Volatilidad**. Al cortar el suministro eléctrico, la configuración se pierde por completo.
* **Solución de Arquitectura:** Las tarjetas FPGA (como la Digilent Nexys 4 DDR) integran en la placa un chip de memoria no volátil externa (**Quad-SPI Flash**) que almacena el archivo binario (*bitstream*). Al encender el circuito, el chip FPGA carga automáticamente los datos de la Flash a sus celdas SRAM internas.

---

## 4. La Macrocelda Lógica de Salida (OLMC)

La Macrocelda Lógica de Salida (típica en dispositivos GAL22V10 y CPLDs) es el bloque que dota de versatilidad a la salida del plano AND-OR:

```
 [Términos Producto AND] 
           |
       +---v---+
       |   OR  |
       +---+---+
           |
           +--------------------+
           |                    |
         +-v-+                +-v-+
         |D Q|---(Q)--------->|   |
         |   |                |   |
CLK ---->|>  |                |MUX|---->[ Inversor/Buffer ]---> Pin I/O
RESET -->|   |                | 1 |      Controlado por OE
         +---+                +---+             ^
           ^                    ^               |
           |                    |          (Producto AND)
           +----(Polaridad)-----+               |
           |                                    |
           +------------(Feedback al Arreglo AND)
```

### 4.1 Modos de Configuración de la OLMC
Mediante bits de configuración programables en multiplexores internos, la OLMC puede configurarse como:
1. **Salida Combinacional Activa en Alto o Activa en Bajo:** El resultado de la compuerta OR pasa directamente a la salida atravesando o no un inversor programable.
2. **Salida Registrada (Secuencial):** El resultado de la compuerta OR entra a la terminal de datos $D$ de un Flip-Flop síncrono. La salida se actualiza en el flanco de reloj.
3. **Entrada Dedicada:** El buffer tri-state de salida se deshabilita de forma permanente y la terminal externa funciona como entrada pura, realimentando su estado hacia la matriz AND.
4. **Pin Bidireccional (I/O) con Tercer Estado:** Una línea proveniente de la matriz AND controla la señal *Output Enable* ($OE$) del buffer tri-state.

---

## 5. CPLDs vs FPGAs

| Característica | CPLD *(Complex PLD)* | FPGA *(Field-Programmable Gate Array)* |
| :--- | :--- | :--- |
| **Arquitectura** | Arreglos de macroceldas agrupadas en bloques funcionales conectados a una matriz central (GIM). | Matriz bidimensional distribuida de Bloques Lógicos Configurables (**CLB** o Slices) y canales de ruteo. |
| **Elemento Lógico Básico** | Macrocelda con compuerta OR amplia (soporta funciones con muchos términos producto). | **LUT** (*Look-Up Table*) de 4 a 6 entradas + Flip-Flop dedicado. |
| **Densidad Lógica** | Baja a Media (cientos o miles de compuertas equivalentes). | Muy Alta a Extrema (millones de compuertas equivalentes, miles de LUTs y FFs). |
| **Determinismo Temporal** | **Predecible y constante**. El retardo entre pines está acotado por la matriz GIM fija. | Variable. Depende estrictamente del algoritmo de ubicación y ruteo (*Place & Route*). Requiere análisis estático de tiempos (STA). |
| **Volatilidad** | Típicamente **No volátil** (memoria Flash/EEPROM embebida en el mismo silicio). | **Volátil** (requiere chip externo SPI Flash para arranque). |
| **Aplicaciones Comunes** | Lógica de arranque (*Boot*), decodificación rápida de buses de microprocesador, máquinas de estado de ultra-baja latencia. | Procesamiento digital de señales (DSP), aceleradores de Inteligencia Artificial, SoCs embebidos (RISC-V/MicroBlaze), controladores de video y comunicaciones masivas. |

---

## 6. Estructura Interna de una FPGA Moderna (Arquitectura Xilinx Artix-7)

Las FPGAs modernas como la **Artix-7 XC7A100T** de la tarjeta Nexys 4 DDR no emplean matrices de diodos o transistores en compuertas AND/OR, sino bloques funcionales modulares:

```
+---------------------------------------------------------------+
|                      Bloques de I/O (IOBs)                    |
+----+-----------------------------------------------------+----+
|    |                                                     |    |
| I  |   [CLB] <---> [Switch Matrix] <---> [CLB]           | I  |
| O  |     ^                 ^                ^            | O  |
| B  |     |                 |                |            | B  |
| s  |   [Switch Matrix] <-> [Block RAM] <-> [DSP48E1]     | s  |
|    |     |                 |                |            |    |
|    |   [CLB] <---> [Switch Matrix] <---> [CLB]           |    |
+----+-----------------------------------------------------+----+
|                      Bloques de I/O (IOBs)                    |
+---------------------------------------------------------------+
```

1. **Tablas de Búsqueda (LUT - Look-Up Table):**
   * Una LUT de $k$ entradas es físicamente una pequeña memoria SRAM de $2^k \times 1$ bits direccionada por las $k$ entradas lógicas.
   * La familia Artix-7 cuenta con **LUTs de 6 entradas (LUT6)** que pueden implementar **cualquier** función booleana arbitraria de hasta 6 variables con un retardo idéntico e independiente de la complejidad matemática de la función.
2. **Slices y CLBs (Configurable Logic Blocks):**
   * Cada CLB de Artix-7 contiene dos *Slices* (SliceL y SliceM).
   * Cada Slice agrupa 4 LUTs de 6 entradas, 8 Flip-Flops síncronos, multiplexores aritméticos dedicados y cadenas de acarreo rápido (*Fast Carry Chains*).
3. **Memoria Embebida (Block RAM):** Bloques de RAM dedicados de alta velocidad (en Artix-7 bloques de 36 Kbits configurables como dos bloques independientes de 18 Kbits).
4. **Slices DSP (DSP48E1):** Unidades dedicadas con multiplicadores $25 \times 18$, sumadores y acumuladores de 48 bits para filtrado digital y cómputo matemático.
5. **Redes de Reloj Global (Clock Routing):** Árboles balanceados con buffers `BUFG` y módulos gestores de reloj con lazo de enganche de fase (`PLL` y `MMCM`) para asegurar *skew* (desfase) mínimo.

---

## 7. Modelado de Memorias y Generación en VHDL (De las Diapositivas)

El documento *Dispositivos.pdf* detalla cómo modelar arreglos de memoria tipo ROM/RAM y sintaxis de generación paramétrica de hardware en VHDL.

### 7.1 Modelado de una Memoria ROM en VHDL
Una memoria se describe como un arreglo multidimensional de palabras binarias:

```vhdl
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL; -- Estándar moderno preferido sobre std_logic_arith

entity memoria1 is
    Port (
        direc : in  std_logic_vector(1 downto 0); -- Bus de direcciones de 2 bits (4 localidades)
        S     : out std_logic_vector(6 downto 0)  -- Bus de salida (catodos display 7 segmentos)
    );
end entity memoria1;

architecture arch_memoria1 of memoria1 is
    -- Definición de un tipo arreglo para 4 palabras de 7 bits
    type tipo_memoria is array (0 to 3) of std_logic_vector(6 downto 0);
    
    -- Inicialización del contenido de la ROM (Ánodo común: '0' enciende el segmento)
    constant ROM : tipo_memoria := (
        0 => "1100000", -- Patrón 0
        1 => "1000001", -- Patrón 1
        2 => "0001000", -- Patrón 2
        3 => "0011000"  -- Patrón 3
    );
begin
    -- Asignación combinacional indexada convirtiendo el vector a entero
    S <= ROM(to_integer(unsigned(direc)));
end architecture arch_memoria1;
```

### 7.2 Sentencias Concurrentes de Generación Hardware (`generate`)
Permiten replicar bloques lógicos o instanciarlos condicionalmente de forma paramétrica:
* **Bucle `for - generate`:** Instancia de forma automática $N$ réplicas idénticas de componentes (e.g., construir un sumador de 16 bits en cascada a partir de 16 semisumadores).
  ```vhdl
  gen_bloques: for i in 0 to 7 generate
      -- Sentencias concurrentes o instanciaciones de componentes
      U_inst: compuerta_and port map (
          a => vector_a(i),
          b => vector_b(i),
          y => vector_salida(i)
      );
  end generate gen_bloques;
  ```
* **Condicional `if - generate`:** Incluye o descarta una sección de hardware en tiempo de síntesis según el valor de un parámetro `generic`. *(No posee cláusulas `else` o `elsif`)*.
