# Simulación de prácticas (GHDL + visor web)

Guía para **simular las prácticas de la asignatura sin necesidad de tener la
placa conectada**. Todo se apoya en GHDL (simulador VHDL) y en un pequeño
arnés de Makefiles compartidos.

> Si todavía no tienes el toolchain instalado, empieza por
> [`06_entorno_libre_openxc7_linux.md`](./06_entorno_libre_openxc7_linux.md)
> o ejecuta `make setup` desde la raíz del repositorio.

---

## 1. Idea general

Cada práctica vive en `practicas/<id>/` y contiene:

| Fichero | Para qué sirve |
| --- | --- |
| `<top>.vhd` | El circuito sintetizable (la entidad que se va a la FPGA). |
| `<top>_tb.vhd` | El **testbench**: genera estímulos y comprueba la respuesta con `assert`. |
| `Makefile` | Tres líneas: nombre del proyecto, tiempo de simulación e `include flow/nexys4ddr.mk`. |
| `practica.json` | Manifiesto con entidad, generics, puertos y testbenches. Lo usa el visor web. |
| `README.md` | Objetivo, mapa de pines y comandos de la práctica. |

El fichero `flow/nexys4ddr.mk` contiene **todo** el flujo compartido: análisis
con GHDL, síntesis con Yosys, place & route con nextpnr, bitstream y
programación. `flow/tb_utils.vhd` es un package con utilidades de testbench
(`clk_gen`, `pulsar`, `comprobar`, `fin_sim`) que se añade solo a la simulación.

---

## 2. Comandos desde la raíz

```bash
make setup        # instala/verifica el toolchain (una vez)
make doctor       # comprueba herramientas, XDC, chipdb y placa conectada
make list         # lista prácticas y testbenches descubiertos
make test         # regresión: ejecuta TODOS los testbenches
make test-json    # igual, y escribe informe-simulacion.json
make sim P=p07_flipflops TB=banco_ff_tb.vhd        # uno solo
make ejemplo      # genera el bitstream de ejemplo_contador
make clean        # borra los build/ de las prácticas
```

`make test` usa `tools/ci/simular.sh`. Cada testbench se ejecuta con
`FORCE_SIM=1`, así que una pasada nunca reutiliza el resultado de la anterior.
El script devuelve error si **cualquier** `assert` falla.

### Cambiar generics sin editar código

```bash
make -C practicas/p07_flipflops sim TB=banco_ff_tb.vhd \
     SIM_ARGS="-gDIVISOR=5"
```

`SIM_ARGS` se pasa directamente a `ghdl -r`. Los testbenches de las prácticas
07, 08 y 09 están escritos para seguir siendo válidos con otros valores.

---

## 3. Comandos dentro de una práctica

```bash
cd practicas/p06_multiplexor
make            # genera el bitstream (.bit)
make sim        # simula el testbench y genera build/onda-<tb>.vcd
make wave       # abre GTKWave con esa onda
make synth      # solo síntesis (netlist JSON)
make pnr        # solo place & route
make program    # graba la FPGA por JTAG (volátil)
make doctor     # diagnóstico del entorno
make clean      # borra build/
```

Para simular otro testbench de la misma carpeta:

```bash
make sim TB=bcd7seg_tb.vhd
```

---

## 4. Escribir un testbench

La regla de oro: **un testbench no se limita a imprimir, comprueba**.
Usa `assert ... severity failure` para que GHDL devuelva error si algo falla.

Esqueleto mínimo usando el package común:

```vhdl
library ieee;
use ieee.std_logic_1164.all;

use work.tb_utils.all;

entity mi_circuito_tb is
end entity;

architecture tb of mi_circuito_tb is
    constant PERIODO : time := 10 ns;   -- 100 MHz
    signal clk : std_logic := '0';
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);
begin
    reloj : process begin clk_gen(clk, PERIODO); end process;

    dut : entity work.mi_circuito
        port map (CLK100MHZ => clk, SW => sw, LED => led);

    estimulo : process
    begin
        sw(15) <= '1';                       -- reset
        wait for 10 * PERIODO;
        comprobar(led, x"0000", "reset");

        sw(15) <= '0';
        sw(0)  <= '1';
        wait until led(0) = '1' for 200 * PERIODO;
        comprobar_bit(led(0), '1', "salida tras el estímulo");

        fin_sim("mi_circuito");              -- reporte + std.env.stop
    end process;
end architecture;
```

### Utilidades disponibles (`flow/tb_utils.vhd`)

| Procedimiento | Uso |
| --- | --- |
| `clk_gen(clk, PERIODO)` | Reloj infinito. Llamar una vez desde un proceso. |
| `pulsar(btn, PERIODO, ciclos)` | Simula un botón **activo a nivel bajo** de la Nexys. |
| `comprobar(signal, esperado, etiqueta)` | Compara vectores (o valor entero) y falla si no coinciden. |
| `comprobar_bit(signal, esperado, etiqueta)` | Igual para un solo bit. |
| `fin_sim(etiqueta)` | Imprime el resumen y detiene la simulación limpiamente. |

---

## 5. Interpretar la onda (VCD)

Cada simulación genera `build/onda-<testbench>.vcd`. Con GTKWave:

```bash
make wave
```

Arrastra las señales desde la jerarquía `mi_tb > dut` al panel de ondas.
Recuerda que los botones y el display de la Nexys son **activos a nivel bajo**:
un `0` en `BTN` significa "pulsado" y un `0` en `AN`/`CA` significa "encendido".

El conversor `tools/vcd2json.py` transforma el VCD en JSON para el visor web:

```bash
python3 tools/vcd2json.py practicas/p06_multiplexor/build/onda-mux4_1_tb.vcd \
    -o /tmp/onda.json
```

---

## 6. Errores típicos

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| `latch infered for net ...` | Un proceso combinacional no asigna la señal en todas las ramas. | Asigna primero un valor por defecto (`an <= (others => '1')`) y luego sobrescribe. |
| La simulación nunca termina | Falta `std.env.stop` o un `wait` sin condición. | Usa `fin_sim(...)`. |
| `no declaration for "to_unsigned"` | Falta `use ieee.numeric_std.all;`. | Añádelo al testbench. |
| `signal interface cannot be read` | Un procedimiento declara `out` pero lee la señal. | Usa `inout` (es el caso de `clk_gen`). |
| `interfaces must be separated by ';'` | Generics separados con comas. | Separa los genéricos con `;` en VHDL. |
| `assertion failed` con `severity failure` | El circuito no hace lo esperado. | Lee el mensaje del `report`: dice valor esperado y obtenido. |
| El testbench pasa pero `make test` dice que no hay nada | No hay ficheros `*_tb.vhd` en la carpeta. | Revisa el nombre: debe terminar en `_tb.vhd`. |

---

## 7. Prácticas disponibles y prioridades

| Id | Práctica | Tema | Generic configurable |
| --- | --- | --- | --- |
| `p01_compuertas` | Compuertas lógicas básicas | combinacional | — |
| `p02_formas_canonicas` | Formas canónicas y K-map | combinacional | — |
| `p03_sumador` | Sumador ripple-carry de 4 bits | combinacional | — |
| `p04_comparador` | Comparador de 4 bits | combinacional | — |
| `p05_decodificador` | Decodificador 3 a 8 | combinacional | — |
| `p06_multiplexor` | Multiplexor 4:1 | combinacional | — |
| `p07_flipflops` | Flip-flops D, JK y T | secuencial | `DIVISOR` |
| `p08_registros_contadores` | Registro de desplazamiento + contador mod-N | secuencial | `DIVISOR`, `MODULO` |
| `p09_fsm` | Detector de 1011 Moore vs Mealy | secuencial | `DIVISOR` |
| `ejemplo_contador` | Contador decimal multiplexado (referencia) | secuencial | — |

Para crear el esqueleto de una nueva:

```bash
make practica NUEVA=p10_mi_practica
```
