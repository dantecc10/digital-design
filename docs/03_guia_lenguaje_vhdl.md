# Guía Maestra de Metodología y Programación en VHDL
**Fuente Principal:** *intro_VHDL.pdf* (Marcos Sánchez-Élez, UCM) & *Dispositivos.pdf*  
**Clasificación:** Pilar 3 — Lenguaje de Descripción de Hardware (Sintaxis, Síntesis, FSM y Testbenches)

---

## 1. Filosofía de Diseño: Hardware vs Software

VHDL (*VHSIC Hardware Description Language*) **no es un lenguaje de programación secuencial** como C, Java o Python; es un **lenguaje de modelado y descripción de circuitos electrónicos digitales**.

### 1.1 El Cambio de Mentalidad Indispensable
* **En Software:** Las instrucciones se ejecutan de manera secuencial, una tras otra, modificando posiciones de memoria en un procesador preexistente.
* **En VHDL:** Cada línea de código infiere o describe componentes físicos reales (compuertas lógicas, multiplexores, registros, sumadores) que existen físicamente en el silicio y operan **en paralelo de forma simultánea y continua**.
* **Reglas de Oro:**
  1. *Pensar en compuertas, multiplexores y biestables*, no en variables ni bucles algorítmicos.
  2. *Diferenciar nítidamente la lógica combinacional de la lógica secuencial síncrona*.
  3. *Jamás diseñar relojes condicionados por compuertas (gated clocks)*; utilizar siempre habilitadores de reloj (*clock enables*).
  4. *Evitar bucles combinacionales asíncronos* (retroalimentación sin biestables).

### 1.2 Concurrencia vs Secuencialidad
Considere el siguiente ejemplo clásico:

```vhdl
-- Prog 1
D <= A and B;
S <= D or C;

-- Prog 2
S <= D or C;
D <= A and B;
```

En software tradicional, `Prog 1` y `Prog 2` producirían resultados dispares si `D` no está inicializado. En hardware y en VHDL, **ambos programas describen exactamente el mismo circuito físico** y se comportan de forma 100% idéntica en simulación y en silicio: en cuanto cambie `A` o `B`, la compuerta AND actualiza `D`, y la compuerta OR actualiza `S` tras el retardo físico correspondiente.

---

## 2. Anatomía de un Archivo Fuente VHDL

Un diseño en VHDL consta obligatoriamente de tres secciones fundamentales:
1. **Declaración de Librerías y Paquetes**
2. **Declaración de la Entidad (`entity`)** (Interfaz externa)
3. **Definición de la Arquitectura (`architecture`)** (Comportamiento o estructura interna)

```
+-----------------------------------------------------------+
| Librerías y Paquetes (IEEE.std_logic_1164, etc.)          |
+-----------------------------------------------------------+
| Entidad (Entity): Caja negra, puertos E/S, genéricos      |
|                      +-------------+                      |
|           a -------->|             |--------> s           |
|           b -------->|   CIRCUITO  |                      |
|           clk ------>|             |                      |
|                      +-------------+                      |
+-----------------------------------------------------------+
| Arquitectura (Architecture): Contenido interno           |
|   - Declaraciones (señales internas, componentes)         |
|   - Cuerpo concurrente (asignaciones, procesos, bloques)   |
+-----------------------------------------------------------+
```

### 2.1 Librerías y Paquetes Estándar
Para todo diseño profesional y sintetizable en Xilinx Vivado:

```vhdl
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;  -- Sistema lógico multinivel estándar (std_logic)
use IEEE.NUMERIC_STD.ALL;     -- Tipos signed y unsigned para operaciones aritméticas
```

> [!CAUTION]
> Evite usar los paquetes obsoletos `ieee.std_logic_arith.all` e `ieee.std_logic_unsigned.all`. Fueron extensiones propietarias de Synopsys. El estándar oficial de la IEEE es `ieee.numeric_std.all`.

### 2.2 Declaración de la Entidad (`entity`)
Define las terminales de conexión del módulo con el mundo exterior:

```vhdl
entity sumador_param is
    generic (
        N : integer := 8  -- Parámetro genérico: ancho de palabra de 8 bits por defecto
    );
    port (
        clk  : in  std_logic;
        rst  : in  std_logic;
        a    : in  std_logic_vector(N-1 downto 0);
        b    : in  std_logic_vector(N-1 downto 0);
        cin  : in  std_logic;
        suma : out std_logic_vector(N-1 downto 0);
        cout : out std_logic
    );
end entity sumador_param;
```

#### Modos de Puerto:
* `in`: Puerto de entrada unidireccional (sólo lectura).
* `out`: Puerto de salida unidireccional (sólo escritura). No puede leerse dentro de la arquitectura.
* `inout`: Puerto bidireccional físico (utilizado para buses tri-state con pines de alta impedancia `'Z'`).
* `buffer`: Puerto de salida con capacidad de retrolectura interna (poco recomendado en síntesis jerárquica moderna; es preferible usar una señal interna `signal` auxiliar y mapearla al `out`).

---

## 3. Tipos de Datos y Objetos en VHDL

### 3.1 Tipos de Datos Fundamentales
1. **`std_logic`:** Estándar IEEE 1164 para modelar voltajes físicos con 9 valores:
   * `'0'`: Nivel lógico bajo (0V / GND) - Fuerte
   * `'1'`: Nivel lógico alto ($V_{DD}$ / 3.3V) - Fuerte
   * `'Z'`: Alta impedancia (tri-state desconectado)
   * `'X'`: Valor desconocido o conflicto de contención eléctrica (fuerte)
   * `'U'`: No inicializado en simulación
   * `'W'`, `'L'`, `'H'`, `'-'`: Valores débiles y condición "don't care"
2. **`std_logic_vector(n-1 downto 0)`:** Bus de $n$ líneas de `std_logic`. El orden estándar es `(n-1 downto 0)` para que el bit $n-1$ represente el MSB.
3. **`unsigned` / `signed`:** Definidos en `numeric_std`. Permiten realizar operaciones aritméticas directas (`+`, `-`, `*`, `<`, `>`) respetando representación binaria pura o complemento a 2.
4. **`integer range min to max`:** Enteros acotados (el sintetizador optimiza la cantidad de bits físicos estrictamente necesarios).
5. **`boolean`:** Valores `true` y `false`.

### 3.2 Objetos VHDL: Constantes, Señales y Variables

| Objeto | Ámbito de Declaración | Operador de Asignación | Comportamiento Temporal / Semántica |
| :--- | :--- | :---: | :--- |
| **`constant`** | Paquete, Entidad, o Arquitectura | `:=` | Invariable. Se fija en compilación/síntesis. |
| **`signal`** | En la parte declarativa de la arquitectura (NUNCA dentro de un proceso) | `<=` | **Representa un cable o pista física**. Su actualización es diferida (*programada* para el siguiente delta o ciclo de reloj). Todos los valores asignados se hacen efectivos al finalizar el paso de simulación. |
| **`variable`** | Exclusivamente dentro de un `process` o subprograma | `:=` | **Memoria local computacional**. Su actualización es **inmediata** en la siguiente línea del código secuencial. |

#### Demostración Crítica del Efecto Señal vs Variable:
```vhdl
-- Con SEÑALES (signal a, b: integer := 0;):
process(clk)
begin
    if rising_edge(clk) then
        a <= b + 1;
        b <= a + 1;
    end if;
end process;
-- En el flanco de reloj, 'a' recibe el valor previo de 'b'+1, y 'b' recibe el valor previo de 'a'+1 simultáneamente.

-- Con VARIABLES (variable x, y: integer := 0;):
process(clk)
begin
    if rising_edge(clk) then
        x := y + 1; -- x se actualiza INMEDIATAMENTE
        y := x + 1; -- y recibe el NUEVO valor de x + 1
    end if;
end process;
```

---

## 4. Modelado Combinacional Concurrente

Todas las sentencias escritas directamente entre el `begin` y el `end` de la arquitectura se ejecutan en paralelo.

### 4.1 Asignación Condicional (`when - else`)
Sintetiza circuitos combinacionales con una estructura de prioridad implícita (multiplexor jerárquico):

```vhdl
salida <= val_1 when condicion_1 else
          val_2 when condicion_2 else
          val_3 when condicion_3 else
          val_defecto;
```

*Ejemplo: Circuito de Mayoría de 3 entradas:*
```vhdl
f <= '1' when x = "011" or x = "101" or x = "110" or x = "111" else '0';
```

### 4.2 Asignación Seleccionada (`with - select`)
Sintetiza multiplexores puros o decodificadores sin prioridad en las opciones. Debe ser **exhaustiva** (cubrir todas las posibles combinaciones del vector de selección mediante `when others`):

```vhdl
with x select
    f <= '1' when "011" | "101" | "110" | "111",
         '0' when others;
```

*Ejemplo: Decodificador BCD a 7 Segmentos (Ánodo Común, cátodos activos en '0'):*
```vhdl
with bcd select
    catodos <= "1000000" when "0000", -- 0
               "1111001" when "0001", -- 1
               "0100100" when "0010", -- 2
               "0110000" when "0011", -- 3
               "0011001" when "0100", -- 4
               "0010010" when "0101", -- 5
               "0000010" when "0110", -- 6
               "1111000" when "0111", -- 7
               "0000000" when "1000", -- 8
               "0010000" when "1001", -- 9
               "1111111" when others; -- Apagado
```

---

## 5. Modelado Secuencial dentro de Procesos (`process`)

Un `process` es un bloque que se comporta externamente como una sentencia concurrente, pero internamente evalúa sus sentencias en orden secuencial.

```vhdl
etiqueta_proc: process (lista_de_sensibilidad)
    -- Declaración de variables locales
    variable v_temp : integer;
begin
    -- Sentencias secuenciales (if, case, bucles)
end process etiqueta_proc;
```

### 5.1 Regla Crítica de la Lista de Sensibilidad
* **Para lógica combinacional:** La lista de sensibilidad **DEBE incluir todas y cada una de las señales que se leen** a la derecha de las asignaciones o en las condiciones de los `if` o `case`.
  > [!WARNING]
  > Si olvida una señal en un proceso combinacional, la simulación fallará al no actualizarse cuando cambie dicha señal, mientras que el sintetizador de Xilinx ignorará la omisión e implementará el circuito con la compuerta física, provocando una peligrosa divergencia entre simulación y silicio.
* **Para lógica secuencial síncrona:** La lista de sensibilidad contiene **únicamente el reloj (`clk`)** y, si el diseño usa reset asíncrono, la señal de **reset (`rst`)**. Jamás incluya señales síncronas de datos.

### 5.2 Estructura `if - elsif - else`
```vhdl
if condicion_1 then
    -- sentencias
elsif condicion_2 then
    -- sentencias
else
    -- sentencias por defecto
end if;
```

### 5.3 Estructura `case - when`
```vhdl
case selector is
    when valor_1 =>
        -- sentencias
    when valor_2 | valor_3 =>
        -- sentencias
    when others =>
        -- sentencias obligatorias si el tipo no está totalmente cubierto
end case;
```

### 5.4 Prevención de Latches Indeseados en Síntesis
Un error crítico recurrente en principiantes es la **inferencia accidental de cerrojos (latches)**. En hardware, si una señal no recibe un valor asignado en todas y cada una de las bifurcaciones de un proceso combinacional, el compilador debe conservar el valor anterior, generando un latch transparente sensible a nivel que arruina el rendimiento y la estabilidad temporal.

#### Solución de Diseño: Asignaciones por Defecto
```vhdl
process (a, b, sel)
begin
    -- 1. ASIGNACIÓN POR DEFECTO AL INICIO DEL PROCESO
    salida <= '0';
    flag   <= '0';
    
    -- 2. CONDICIONES ESPECÍFICAS
    if sel = "01" then
        salida <= a and b;
    elsif sel = "10" then
        salida <= a or b;
        flag   <= '1';
    end if;
    -- No se genera ningún latch porque 'salida' y 'flag' siempre tienen un valor garantizado.
end process;
```

---

## 6. Lógica Secuencial Síncrona: Flip-Flops, Contadores y Registros

### 6.1 Flip-Flop D con Reset Asíncrono (Estándar recomendado)
El reset se evalúa inmediatamente sin esperar al flanco del reloj:

```vhdl
process (clk, rst)
begin
    if rst = '1' then
        q <= '0';
    elsif rising_edge(clk) then
        if en = '1' then
            q <= d;
        end if;
    end if;
end process;
```

### 6.2 Flip-Flop D con Reset Síncrono
El reset se evalúa únicamente en el flanco ascendente del reloj:

```vhdl
process (clk)
begin
    if rising_edge(clk) then
        if rst = '1' then
            q <= '0';
        elsif en = '1' then
            q <= d;
        end if;
    end if;
end process;
```

### 6.3 Contador Síncrono Parametrizable con Enable y Reset
```vhdl
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

entity contador_binario is
    generic (
        BITS : integer := 8
    );
    port (
        clk    : in  std_logic;
        rst    : in  std_logic;
        enable : in  std_logic;
        cuenta : out std_logic_vector(BITS-1 downto 0);
        tc     : out std_logic -- Terminal Count (fin de cuenta)
    );
end entity contador_binario;

architecture rtl of contador_binario is
    signal reg_cuenta : unsigned(BITS-1 downto 0);
begin
    process (clk, rst)
    begin
        if rst = '1' then
            reg_cuenta <= (others => '0');
        elsif rising_edge(clk) then
            if enable = '1' then
                reg_cuenta <= reg_cuenta + 1;
            end if;
        end if;
    end process;

    cuenta <= std_logic_vector(reg_cuenta);
    -- Generación de pulso cuando alcanza el valor máximo (todos en '1')
    tc <= '1' when reg_cuenta = (2**BITS - 1) else '0';
end architecture rtl;
```

---

## 7. Diseño de Máquinas de Estados Finitas (FSM)

En VHDL profesional, los estados se definen utilizando tipos enumerados abstractos (`type estado_t is (...)`), lo que permite que el software de síntesis (Vivado) elija automáticamente la codificación más eficiente (Binary, Gray o One-Hot).

### 7.1 Modelo Canónico de Dos Procesos (Recomendado)
* **Proceso 1 (Secuencial síncrono):** Actualiza el estado presente en el flanco de reloj con reset.
* **Proceso 2 (Combinacional puro):** Determina las transiciones al estado siguiente y calcula las salidas.

```
       +-----------------------+
Entradas ------>|                       |----(Salidas Mealy)
       | Lógica de Estado      |
       | Siguiente y Salidas   |------(Estado Siguiente)
       | (Proceso Combinacional)|                 |
       +-----------------------+                 v
                   ^                         +-------+
                   |                         | Reg.  |
                   +-------(Estado Presente)-| Estado|<-- CLK / RST
                                             | (Proc.|
                                             | Sínc.)|
                                             +-------+
```

#### Código Canónico VHDL:
```vhdl
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity fsm_control is
    port (
        clk     : in  std_logic;
        rst     : in  std_logic;
        inicio  : in  std_logic;
        listo   : in  std_logic;
        activar : out std_logic;
        fin     : out std_logic
    );
end entity fsm_control;

architecture comportamiento of fsm_control is
    type estado_t is (REPOSO, ESPERA, PROCESANDO, FINALIZADO);
    signal estado_actual, estado_siguiente : estado_t;
begin

    -- PROCESO 1: Registro de Estado Síncrono
    p_registro_estado: process (clk, rst)
    begin
        if rst = '1' then
            estado_actual <= REPOSO;
        elsif rising_edge(clk) then
            estado_actual <= estado_siguiente;
        end if;
    end process p_registro_estado;

    -- PROCESO 2: Lógica Combinacional de Transición y Salidas (Moore)
    p_logica_estados: process (estado_actual, inicio, listo)
    begin
        -- Asignaciones por defecto
        estado_siguiente <= estado_actual;
        activar          <= '0';
        fin              <= '0';

        case estado_actual is
            when REPOSO =>
                if inicio = '1' then
                    estado_siguiente <= ESPERA;
                end if;

            when ESPERA =>
                activar <= '1';
                if listo = '1' then
                    estado_siguiente <= PROCESANDO;
                end if;

            when PROCESANDO =>
                activar <= '1';
                estado_siguiente <= FINALIZADO;

            when FINALIZADO =>
                fin <= '1';
                estado_siguiente <= REPOSO;

            when others =>
                estado_siguiente <= REPOSO;
        end case;
    end process p_logica_estados;

end architecture comportamiento;
```

---

## 8. Metodología Algorítmica ASM: Ruta de Datos y Unidad de Control

La arquitectura ASM (*Algorithmic State Machine*) descompone sistemas digitales complejos en dos subsistemas desacoplados:
1. **Ruta de Datos (Datapath):** Aloja los recursos de procesamiento (registros de almacenamiento, sumadores, comparadores, ALUs, multiplexores). Produce señales de estado o banderas (*flags*, e.g., $Z=1$, $Cout$).
2. **Unidad de Control (FSM Controller):** Máquina de estados finita que lee las banderas de estado del Datapath y las entradas externas, y genera señales de control para habilitar registros, multiplexores o funciones de la ALU en el ciclo adecuado.

```
                  +---------------------------+
  Entradas Ext. ->|                           |
                  |     UNIDAD DE CONTROL     |
 Banderas (Flags)-|           (FSM)           |
                  |                           |--+
                  +---------------------------+  | Señales de Control
                                                 | (load, enable, sel)
                                                 v
                  +---------------------------+  |
  Datos Entrada ->|                           |<-+
                  |       RUTA DE DATOS       |
                  |         (DATAPATH)        |--> Salidas de Datos
                  +---------------------------+
```

---

## 9. Descripción Estructural Jerárquica (`component` y `port map`)

Permite ensamblar diseños modulares de gran escala a partir de bloques pequeños probados:

```vhdl
architecture estructural of sumador_4bits is
    -- 1. Declaración del componente a instanciar
    component full_adder is
        port (
            a, b, cin : in  std_logic;
            sum, cout : out std_logic
        );
    end component full_adder;

    -- 2. Señales internas de interconexión
    signal c : std_logic_vector(3 downto 0);
begin
    -- 3. Instanciación con asociación nominal (=>)
    FA0: full_adder port map (
        a    => a_vec(0),
        b    => b_vec(0),
        cin  => cin_ext,
        sum  => s_vec(0),
        cout => c(0)
    );

    FA1: full_adder port map (
        a    => a_vec(1),
        b    => b_vec(1),
        cin  => c(0),
        sum  => s_vec(1),
        cout => c(1)
    );
    -- ...
end architecture estructural;
```

---

## 10. Bancos de Pruebas (Testbenches) para Simulación

Un *Testbench* es un entorno de simulación que envuelve a la Unidad Bajo Prueba (UUT - *Unit Under Test*). No tiene puertos físicos y **no es sintetizable** (emplea comandos temporales como `wait for`).

```vhdl
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity tb_fsm_control is
-- Entidad vacía sin puertos
end entity tb_fsm_control;

architecture test of tb_fsm_control is
    -- 1. Declaración del componente UUT
    component fsm_control is
        port (
            clk     : in  std_logic;
            rst     : in  std_logic;
            inicio  : in  std_logic;
            listo   : in  std_logic;
            activar : out std_logic;
            fin     : out std_logic
        );
    end component fsm_control;

    -- 2. Señales de estímulo locales
    signal clk     : std_logic := '0';
    signal rst     : std_logic := '1';
    signal inicio  : std_logic := '0';
    signal listo   : std_logic := '0';
    signal activar : std_logic;
    signal fin     : std_logic;

    -- Constante de período de reloj (100 MHz = 10 ns)
    constant CLK_PERIOD : time := 10 ns;
begin

    -- 3. Instanciación de la UUT
    uut: fsm_control port map (
        clk => clk, rst => rst, inicio => inicio,
        listo => listo, activar => activar, fin => fin
    );

    -- 4. Proceso generador del oscilador de reloj
    p_clk: process
    begin
        clk <= '0';
        wait for CLK_PERIOD / 2;
        clk <= '1';
        wait for CLK_PERIOD / 2;
    end process p_clk;

    -- 5. Proceso generador de estímulos y verificación con assert
    p_stim: process
    begin
        -- Inicialización en Reset
        rst <= '1';
        wait for 25 ns;
        rst <= '0';
        wait for 20 ns;

        -- Iniciar ciclo
        inicio <= '1';
        wait for 10 ns;
        inicio <= '0';
        wait for 20 ns;

        -- Señalizar que el periférico está listo
        listo <= '1';
        wait for 10 ns;
        listo <= '0';

        -- Verificación automática mediante aserción
        wait for 40 ns;
        assert fin = '1'
            report "ERROR: La máquina no generó la señal FIN en el ciclo esperado!"
            severity error;

        report "Simulación completada con éxito." severity note;
        wait; -- Detiene la ejecución indefinidamente
    end process p_stim;

end architecture test;
```
