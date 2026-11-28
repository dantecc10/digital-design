# Entorno libre para la Nexys 4 DDR en Linux (openXC7)

Guía de instalación y uso del toolchain abierto que permite escribir VHDL,
simular, sintetizar, implementar y grabar la Nexys 4 DDR **sin Vivado y sin
Windows**.

> El objetivo de este documento es que una vez leido, `make ejemplo` funcione
> en una maquina Linux limpia con Pop!_OS/Ubuntu/Debian.

---

## 1. Que es y por que

Vivado es la herramienta oficial de AMD/Xilinx y solo se distribuye para
Windows y Linux (version de pago limitada en Linux). Es un programa enorme,
consume mas de 20 GB y exige licencia. Para el coursework de la asignatura,
la alternativa es el proyecto **openXC7**, que reconstruye el flujo de Xilinx
con herramientas libres:

| Fase | Herramienta | Que hace |
| --- | --- | --- |
| Análisis y simulación | **GHDL** | Compila y simula VHDL, genera la onda VCD |
| Síntesis | **Yosys** + plugin `ghdl` | VHDL → netlist de puertas |
| Implementación | **nextpnr-xilinx** + **Project X-Ray** | Coloca y enruta, lee la base de datos de la FPGA |
| Empaquetado | **fasm2frames** + **xc7frames2bit** | Netlist → `.bit` |
| Programación | **openFPGALoader** | Graba el `.bit` por USB/JTAG |

Ventajas: todo se instala desde un solo comando, ocupa unos 6 GB, no hay
licencias, y la sintaxis VHDL es estándar (`--std=08`).

---

## 2. Requisitos

- Linux x86_64 con `curl`, `tar`, `xz-utils` y `bzip2`
- ~20 GB libres en el disco
- La placa Nexys 4 DDR con su cable USB (solo para programar)

Comprobación rápida:

```bash
uname -m          # debe decir x86_64
df -h /           # >= 20 GB disponibles
```

---

## 3. Instalación

```bash
git clone https://github.com/usuario/digital-design.git
cd digital-design
bash tools/setup/bootstrap-openxc7.sh
```

El script hace tres cosas:

1. Instala Nix (gestor de paquetes) en modo *single-user* y activa los
   *flakes* en `~/.config/nix/nix.conf`.
2. Instala GTKWave para ver las ondas.
3. Descarga e instala en `/etc/udev/rules.d` las reglas de openFPGALoader, que
   son las que permiten hablar con la placa sin `sudo`.

Las reglas udev necesitan privilegios de administrador. Si el script avisa de
que no ha podido instalarlas, ejecútalo con `sudo` o instala solo el fichero:

```bash
sudo install -m 0644 70-openfpgaloader.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
```

### Nota sobre `nix.conf`

El script deja el sandbox en modo `relaxed`, necesario porque el contenido
del flake se lee desde el disco del repositorio:

```
experimental-features = nix-command flakes
sandbox = relaxed
```

---

## 4. Primeros comandos

> Estado verificado: con este repositorio, el ejemplo `practicas/ejemplo_contador`
> simula (GHDL 6.0.0), sintetiza (Yosys 0.67), se implementa a 284 MHz sobre
> 100 MHz con nextpnr y produce un `contador_7seg.bit` de 3.7 MB válido. Falta
> unicamente conectar la placa para grabarlo.

Desde la raíz del repositorio:

```bash
make doctor    # comprueba herramientas y si la placa esta conectada
make test      # simula todos los testbenches
make ejemplo   # genera el bitstream de la practica de referencia
```

O dentro de cualquier práctica:

```bash
cd practicas/ejemplo_contador
make sim                  # simula y deja build/onda-contador_7seg_tb.vcd
make wave                 # abre GTKWave con la onda
make                      # sintetiza, implementa y genera el .bit
make program              # graba el .bit en la FPGA (volatil)
make program-flash        # lo graba en la flash de la tarjeta (persiste)
```

El fichero resultante está en `practicas/ejemplo_contador/build/contador_7seg.bit`.

---

## 5. Estructura de una práctica

```text
practicas/mi_practica/
├── Makefile          # include del flujo comun
├── mi_practica.vhd   # codigo sintetizable (lo que va a la FPGA)
└── mi_practica_tb.vhd# testbench (solo simulacion, nunca se sintetiza)
```

Para crear el esqueleto de una práctica nueva:

```bash
make practica NUEVA=p01_luz_intermitente
```

Reglas de oro:

- En VHDL **sintetizable** usa `ieee.std_logic_1164` e `ieee.numeric_std`.
  Nada de `std_logic_arith` ni `std_logic_unsigned`: no son estándar y
  algunos sintetizadores ya no los aceptan.
- Los procesos con `wait` o con ficheros (`readline`, `assert ... file`)
  solo pueden existir en el testbench.
- Los puertos deben llamarse **exactamente** como en el XDC, con las mismas
  mayúsculas: `CLK100MHZ`, `BTN`, `LED`, `AN`, `CA`, `DP`, `SW`, `JA`...
- En el testbench instanciá el DUT con el **nombre de la entidad**:

  ```vhdl
  dut : entity work.mi_practica
      port map (CLK100MHZ => clk, LED => led);
  ```

---

## 6. Restricciones (XDC)

`constraints/Nexys-4-DDR-Master.vivado.xdc` es el fichero original de
Digilent, con todas las líneas comentadas para que se elija a mano qué usar.
Con nextpnr ese fichero **no** sirve tal cual:

- nextpnr no acepta el `;` final de cada línea y descarta silenciosamente
  los espacios dentro de `[get_ports { LED[0] }]`.
- nextpnr lee las restricciones con `-x`/`--xdc` y **falla** si algún puerto
  del diseño no tiene pin asignado
  (`unconstrained IO not supported`).

`tools/xdc2nextpnr.py` resuelve las dos cosas: quita comentarios, elimina los
puntos y comas, normaliza los espacios de los selectores y renombra los
segmentos y botones a vectores (`CA` → `CA[0..6]`, `BTN[0..4]`) para que
coincidan con una entidad VHDL. El resultado está en
`constraints/nexys4ddr-master.xdc`, y como nextpnr ignora las restricciones
de puertos que no existen en el diseño, se puede usar el XDC **completo** de
la placa en todas las prácticas.

Para regenerarlo o ver los grupos disponibles:

```bash
tools/xdc2nextpnr.py constraints/Nexys-4-DDR-Master.vivado.xdc
tools/xdc2nextpnr.py --list constraints/nexys-4-DDR-Master.vivado.xdc
```

### Pines útiles

| Señal | Pin | Notas |
| --- | --- | --- |
| `CLK100MHZ` | `E3` | 100 MHz, periodo de 10 ns |
| `SW(0..15)` | `J15 L16 M13 R15 R17 T18 U18 R13` (LVCMOS18: `T8 U8`), `R16 T11 H6 U12 U11 V10` | interruptores |
| `LED(0..15)` | `H17 K15 J13 N14 R18 V17 U17 U16 V16 T15 U14 T11 V15 V14 V12 V11` | |
| `BTN(0..4)` | `N17 M18 P17 M17 P18` | centro, arriba, izquierda, derecha, abajo; activos a **nivel bajo** |
| `AN(0..7)` | `J17 J18 T9 J14 P14 T14 K2 U13` | anodos, activos a nivel bajo |
| `CA(0..6)` | `T10 R10 K16 K13 P15 T11 L18` | segmentos a..g, activos a nivel bajo |
| `DP` | `H15` | punto decimal, activo a nivel bajo |

El XDC nombra el botón centro de dos formas: como `CPU_RESETN` (pin `C12`,
el de reset de la placa) y como `BTN[0]` (pin `N17`, el botón central de la
Nexys 4). Son señales distintas: usa `BTN(0)`, que sí es un botón pulsable, y
no declares las dos a la vez.

El XDC incluye además los PMOD (`JA`..`JD`), el VGA, la SD, los Expansion
Headers (`XA_*`, `ACL_*`, `TMP_*`), el audio, el UART, el PS/2, el Ethernet y
el QSPI. Están ahí para que puedas usarlos sin editar el fichero.

---

## 7. Problemas frecuentes

**`error: unable to download 'https://api.github.com/...' HTTP error 403`**
Nix está llamando a la API de GitHub y esta se ha pasado de peticiones (se
comparten por IP). La copia local del flake en
`tools/nix/toolchain-nix/` ya está parcheada para descargar los *inputs* por
codeload, así que se usa:

```bash
nix develop path:$PWD/tools/nix/toolchain-nix
```

**`failed to parse target` al ejecutar nextpnr**
Hay un `;` o un espacio dentro de `[get_ports { ... }]` en el XDC. Pasa el
XDC por `tools/xdc2nextpnr.py`.

**`unconstrained IO not supported`**
Algún puerto de tu entidad no aparece en el XDC. Revisa las mayúsculas y el
nombre (`CA`, no `seg`; `AN`, no `anodo`).

**El contador avanza solo o salta varios números**
Los botones son asincrónicos. Sincronízalos con dos flip-flops y detecta el
flanco; si no, el contador contará a 100 millones por segundo. Hay un ejemplo
completo y comentado en `practicas/ejemplo_contador/contador_7seg.vhd`.

**`Permission denied` al programar la placa**
Faltan las reglas udev. Ver la sección 3.

**`Can't load module ./ghdl`**
`yosys -m ghdl` busca el plugin en su propio directorio y en `YOSYS_PLUGIN_PATH`.
En nixpkgs, `yosys-ghdl` es un paquete que solo aporta
`share/yosys/plugins/ghdl.so`, sin binario propio, así que el plugin no aparece
solo. La copia local del flake (`tools/nix/toolchain-nix/flake.nix`) ya lo
añade al `YOSYS_PLUGIN_PATH` del `devShell`; si se usa el flake de upstream
habría que exportarlo a mano:
`export YOSYS_PLUGIN_PATH=$NIX_YOSYS_PLUGIN_DIRS`.

**`Assertion failure: package_info (himbaechel/arch.cc:569)`**
El shim `nextpnr-xilinx` de openXC7 deduce el dispositivo **del nombre del
fichero** de chipdb, así que hay que distinguir:

| Nombre | Qué es |
| --- | --- |
| `xc7a100tcsg324-1` | encapsulación y velocidad: qué placa es |
| `xc7a100tcsg324` | encapsulación: lo que se pasa a `--device` |
| `xc7a100t` | die: una base de datos para todos sus paquetes |

Si el fichero se llama `chipdb-xc7a100t.bin` (el nombre del die) el diseño se
coloca y enruta entero, y nextpnr revienta **al final** con ese error, porque
no sabe qué encapsulación es. La solución es un symlink con el nombre de la
encapsulación, que es lo que hace `make bit`:
`ln -sf chipdb-xc7a100t.bin chipdb/xc7a100tcsg324.bin`.

Ojo también con la ortografía: el die es `x-c-7-a-100-t`, la `c` va **antes**
del número (`xc7a100t`, no `x7a100t`).

**El testbench pasa pero el diseño real sale mal**
Síntoma típico: en simulación un combinacional "funciona" (aunque el
sintetizador proteste con `latch infered for net ...`) y en la placa hay
segmentos o LEDs que se quedan fijos. En un proceso, una `variable` conserva su
valor entre activaciones, así que un `variable x := "1111"` que solo se
reescribe en un camino se queda *pegado* en simulación y oculta el latch. La
forma correcta es asignar la señal entera primero y pisar después solo los bits
que cambian:

```vhdl
process (digito) begin
    an <= (others => '1');            -- valor por defecto, sin latch
    for i in 0 to DIGITOS - 1 loop
        if to_integer(digito) = i then
            an(i) <= '0';
        end if;
    end loop;
end process;
```

**Una aserción del testbench falla a veces y otras no**
Normalmente es la aserción la que está mal: comprobar el estado del multiplexor
en un instante concreto no vale, porque depende de la fase del divisor de
reloj. Hay que mirar una ventana entera de ciclos, como hace la prueba 5 de
`contador_7seg_tb.vhd`.

---

## 8. Sobre el XDC y el reloj

El fichero de Digilent trae `create_clock -period 10.000` en la sección
`## Clock`. El conversor **conserva el periodo** pero descarta el resto de
opciones de `create_clock` (`-add`, `-name`, `-waveform`), que nextpnr no
interpreta. Si en tu XDC hay más comandos `create_clock`, añade a mano el
`create_clock` equivalente en el XDC que le pases a nextpnr, o deja que
nextpnr-xilinx genere el reloj por defecto a partir de la frecuencia
del dispositivo.
