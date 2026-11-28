# ============================================================================
# flow/nexys4ddr.mk - Flujo de diseño para la Nexys 4 DDR con herramientas libres
# ============================================================================
#
# Reemplaza a Vivado: GHDL + Yosys (sintesis VHDL) -> nextpnr-xilinx (place &
# route) -> Project X-Ray (bitstream) -> openFPGALoader (programar la placa).
#
# Uso desde el Makefile de una práctica:
#
#     PROJECT := mi_practica
#     include $(REPO_ROOT)/flow/nexys4ddr.mk
#
# O sin escribir nada: si el directorio se llama como la entidad, este
# Makefile ya trae todo por defecto. Basta con tener mi_practica.vhd y
# mi_practica_tb.vhd al lado.
#
# Objetivos utiles:
#     make sim      simula el testbench y genera build/onda.vcd
#     make wave     abre GTKWave con esa onda
#     make bit      sintetiza, enruta y genera el .bit
#     make program  graba el .bit en la Nexys 4 DDR conectada
#     make doctor   comprueba que el entorno esta completo
#     make clean    borra los artefactos de compilacion
# ============================================================================

# --- Rutas ------------------------------------------------------------------
# El Makefile que incluye este fichero ya sabe cual es; si no, se deduce.
REPO_ROOT  ?= $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
RUN         = $(REPO_ROOT)/tools/env/run.sh

# --- Identidad de la placa --------------------------------------------------
FAMILY ?= artix7
PART   ?= xc7a100tcsg324-1
# Nombre de la placa para openFPGALoader. La Nexys 4 DDR es la Nexys A7-100T.
BOARD  ?= nexys_a7_100

# El chipdb de nextpnr es un fichero POR DIE, y el shim nextpnr-xilinx de
# openXC7 deduce el dispositivo del NOMBRE del fichero. Hay que distinguir:
#
#   xc7a100tcsg324-1  encapsulacion y velocidad, lo que dice "que placa es"
#   xc7a100tcsg324    encapsulacion sin velocidad  -> --device
#   xc7a100t          die  -> una base de datos para TODOS sus paquetes
#
# El fichero que se le pasa a nextpnr tiene que llamarse como la
# encapsulacion (xc7a100tcsg324.bin). Con el nombre del die, nextpnr placea y
# enruta el diseño entero y solo revienta al final con
#   Assertion failure: package_info (himbaechel/arch.cc:569)
# porque no sabe queencapsulacion hay. Ojo: el nombre es x-c-7-a-100-t, la "c" va
# antes del numero de serie.
DIE      := $(shell echo '$(PART)'   | sed -E 's/^(x[a-z0-9]+[0-9]+t).*/\1/')
PKGPART  := $(shell echo '$(PART)'   | sed -E 's/-[0-9]L?$$//')
DBPART   := $(PKGPART)

# Flags de sintesis y de place & route, sobrescribibles desde la linea de
# comandos:  make bit SYNTH_ARGS="-flatten -arch xc7"
SYNTH_ARGS ?= -flatten -abc9 -arch xc7
PNR_ARGS   ?=

# --- Proyecto ---------------------------------------------------------------
PROJECT  ?= $(notdir $(CURDIR))
TOP      ?= $(PROJECT)
VHDL_STD ?= 08

SRCS        ?= $(PROJECT).vhd       # fuente principal del sintetizable
ADDITIONAL_SRCS ?=                   # p.ej. un paquete de funciones
TB          ?= $(PROJECT)_tb.vhd    # testbench, solo simulacion
TB_TOP      ?= $(basename $(notdir $(TB)))
XDC         ?= $(REPO_ROOT)/constraints/nexys4ddr-master.xdc
CHIPDB      ?= $(REPO_ROOT)/chipdb
# Con := el valor se fija al leerse, asi que CHIPDB tiene que estar definido
# ya en este punto: por eso CHIPDB_DIE/CHIPDB_PKG viven aqui y no arriba.
CHIPDB_DIE  = $(CHIPDB)/chipdb-$(DIE).bin
CHIPDB_PKG  = $(CHIPDB)/$(PKGPART).bin
# Ruta a un chipdb ya construido, opcional. Se puede obtener con:
#   nix build path:$PWD/tools/nix/toolchain-nix#nextpnr-xilinx-chipdb.artix7
# y luego:  make bit CHIPDB_PREBUILT=$(nix eval --raw ...)/chipdb-xc7a100t.bin
CHIPDB_PREBUILT ?=
BUILD       ?= build

# GHDL analiza en el orden en que se le pasan los ficheros, asi que un paquete
# tiene que ir antes que el diseño que lo usa: de ahi que las fuentes
# adicionales precedan a la principal.
VHDL_SRCS := $(ADDITIONAL_SRCS) $(SRCS)

# Fuentes de SOLO simulacion: el package con utilidades para testbenches.
# No se meten en VHDL_SRCS para que Yosys no las vea durante la sintesis.
TB_SRCS ?= $(REPO_ROOT)/flow/tb_utils.vhd

# Opciones extra para ghdl -r. Permite, por ejemplo, cambiar generics del
# testbench sin tocar el codigo:  make sim SIM_ARGS="-gDIVISOR=4 -gDIGITOS=1"
SIM_ARGS ?=

JSON     := $(BUILD)/$(PROJECT).json
FASM     := $(BUILD)/$(PROJECT).fasm
FRAMES   := $(BUILD)/$(PROJECT).frames
BIT      := $(BUILD)/$(PROJECT).bit
VCD      := $(BUILD)/onda-$(TB_TOP).vcd   # una onda por testbench
LOG      := $(BUILD)/$(PROJECT).log

# Un objetivo cuya receta fallo se borra, para que el siguiente make no
# siga a partir de un fichero a medias. Un .bit truncado se graba sin error
# y la placa no hace nada: es un fallo muy confuso.
.DELETE_ON_ERROR:

# Variables del entorno del toolchain (las exporta el shellHook de Nix).
# Se resuelven en tiempo de ejecucion porque make no las ve si el usuario
# no esta dentro de `nix develop`.
# Se resuelve en el shell, no con $(shell), porque hace falta esperar a que
# nix develop haya montado el entorno. printenv imprime el VALOR de la
# variable; leerla con 'echo "$1"' solo daria la cadena con su nombre.
nixenv = $$($(RUN) printenv $(1))

PRJXRAY_DB_DIR  = $(call nixenv,PRJXRAY_DB_DIR)
NEXTPNR_XILINX_DIR = $(call nixenv,NEXTPNR_XILINX_DIR)

# El reloj de 100 MHz de la placa. El XDC ya declara create_clock de 10 ns,
# asi que esto solo hace falta si se usa otro reloj o si se cambia la placa.
FREQ ?= 100

# Por defecto se avisa pero no se rompe si el diseño no llega a 100 MHz: en
# un laboratorio importa que la placa haga lo que se le pide, no el timing.
# Poner STRICT_TIMING=1 si lo que se quiere es exigirlo.
STRICT_TIMING ?= 0
ifeq ($(STRICT_TIMING),1)
TIMING_FLAGS :=
else
TIMING_FLAGS := --timing-allow-fail
endif

.PHONY: all
all: $(BIT)

# --- Simulación -------------------------------------------------------------
.PHONY: sim
sim: $(BUILD)/.ghdl-$(TB_TOP)

# Con FORCE_SIM=1 se vuelve a simular aunque no hayan cambiado las fuentes.
# Lo usa el script de regresion (tools/ci/simular.sh) para que cada pasada
# sea real y no se-quede en el sello de la vez anterior.
ifeq ($(FORCE_SIM),1)
$(BUILD)/.ghdl-$(TB_TOP): FUERZA_SIMULACION
endif
.PHONY: FUERZA_SIMULACION
FUERZA_SIMULACION:

$(BUILD)/.ghdl-$(TB_TOP): $(VHDL_SRCS) $(TB) $(TB_SRCS) | $(BUILD)
	@echo "== simulando $(TB_TOP) con GHDL (VHDL-$(VHDL_STD))"
	$(RUN) ghdl -a --std=$(VHDL_STD) --workdir=$(BUILD) $(TB_SRCS) $(VHDL_SRCS) $(TB)
	$(RUN) ghdl -e --std=$(VHDL_STD) --workdir=$(BUILD) -o $(BUILD)/$(TB_TOP) $(TB_TOP)
	$(RUN) ghdl -r --std=$(VHDL_STD) --workdir=$(BUILD) $(TB_TOP) \
	    --assert-level=error --stop-time=$(STOP_TIME) $(SIM_ARGS) --vcd=$(VCD)
	@touch $@

STOP_TIME ?= 2ms

.PHONY: wave
wave:
	@$(MAKE) --no-print-directory sim
	@echo "== abriendo GTKWave con $(VCD)"
	$(RUN) gtkwave $(VCD) &

# --- Síntesis ---------------------------------------------------------------
# El plugin ghdl de Yosys es lo que permite sintetizar VHDL sin Vivado.
$(JSON): $(VHDL_SRCS) | $(BUILD)
	@echo "== sintetizando VHDL con el plugin ghdl de Yosys"
	$(RUN) yosys -m ghdl -p "\
	    ghdl --std=$(VHDL_STD) $(VHDL_SRCS) -e $(TOP); \
	    synth_xilinx $(SYNTH_ARGS) -top $(TOP); \
	    write_json $@" -l $(LOG)
	@grep -E "Number of cells" $(LOG) | tail -1 | sed 's/^/-- /'

.PHONY: synth
synth: $(JSON)

# --- Place & route ----------------------------------------------------------
# El chipdb (.bin) es lo unico que no viene en el repositorio: pesa decenas de
# MB y depende solo de la placa, no del diseno. Se reutiliza entre practicas y
# `make clean` no lo borra (ver distclean).
$(CHIPDB_DIE):
	@mkdir -p $(CHIPDB)
	@echo "== base de datos de nextpnr para el die $(DIE) (se genera una sola vez)"
	@if [ -n "$(CHIPDB_PREBUILT)" ] && [ -f "$(CHIPDB_PREBUILT)" ]; then \
	   echo "   usando la precompilada: $(CHIPDB_PREBUILT)"; \
	   cp "$(CHIPDB_PREBUILT)" $@; \
	 else \
	   echo "   generandola con Project X-Ray, son unos minutos"; \
	   $(RUN) sh -c 'set -e; \
	     python3 "$$NEXTPNR_XILINX_DIR"/share/nextpnr/himbaechel/uarch/xilinx/gen/xilinx_gen.py \
	         --xray "$$PRJXRAY_DB_DIR/$(FAMILY)" --device $(DIE) \
	         --bba $(BUILD)/$(DIE).bba; \
	     "$$NEXTPNR_XILINX_DIR"/bin/bbasm -l $(BUILD)/$(DIE).bba $@; \
	     rm -f $(BUILD)/$(DIE).bba'; \
	 fi

# Un symlink, no una copia: la base de datos son 38 MB y sirve para todos los
# paquetes de ese die.
$(CHIPDB_PKG): $(CHIPDB_DIE)
	@ln -sf $(notdir $(CHIPDB_DIE)) $@

.PHONY: chipdb
chipdb: $(CHIPDB_PKG)

$(FASM): $(JSON) $(XDC) $(CHIPDB_PKG) | $(BUILD)
	@echo "== place & route con nextpnr-xilinx"
	$(RUN) nextpnr-xilinx \
	    --chipdb $(CHIPDB_PKG) \
	    --xdc $(XDC) \
	    --json $(JSON) \
	    --fasm $@ \
	    --freq $(FREQ) \
	    $(PNR_ARGS) $(TIMING_FLAGS) \
	    --log $(BUILD)/pnr.log
	@echo "-- timing:"; grep -E "Max frequency|Info: Program finished" $(BUILD)/pnr.log | tail -2

.PHONY: pnr
pnr: $(FASM)

# --- Bitstream --------------------------------------------------------------
# fasm2frames + xc7frames2bit: el par clasico de Project X-Ray. Las versiones
# nuevas de openXC7 usan fpga-as, que hace lo mismo en un proceso y va 9-120x
# mas rapido, pero necesita Bazel; con este par no hace falta nada mas.
$(BIT): $(FASM)
	@echo "== generando el bitstream con Project X-Ray"
	$(RUN) fasm2frames --part $(PART) \
	    --db-root $(PRJXRAY_DB_DIR)/$(FAMILY) $< > $(FRAMES)
	$(RUN) xc7frames2bit \
	    --part_file $(PRJXRAY_DB_DIR)/$(FAMILY)/$(PART)/part.yaml \
	    --part_name $(PART) \
	    --frm_file $(FRAMES) \
	    --output_file $@
	@ls -lh $@ | awk '{print "-- bitstream: " $$5 "  " $$9}'

.PHONY: bit
bit: $(BIT)

# --- Programar la placa -----------------------------------------------------
# Grabar en la FPGA (volatil): el diseño desaparece al apagar y encender.
.PHONY: program
program: $(BIT)
	@echo "== programando la FPGA por JTAG (volatil, se pierde al apagar)"
	$(RUN) openFPGALoader -b $(BOARD) --bitstream $(BIT)

# Grabar en la memoria flash de la tarjeta: el diseño sigue ahi tras apagar y
# encender, sin volver a usar el cable. Tarda bastante mas.
.PHONY: program-flash
program-flash: $(BIT)
	@echo "== grabando en la memoria flash de la tarjeta (persistente)"
	$(RUN) openFPGALoader -b $(BOARD) --bitstream $(BIT) --flash

# --- Utilidades -------------------------------------------------------------
.PHONY: doctor
doctor:
	@echo "== entorno"
	@echo "repo        : $(REPO_ROOT)"
	@echo "proyecto    : $(PROJECT)  (top: $(TOP))"
	@echo "placa       : $(PART)  familia $(FAMILY)  openFPGALoader '$(BOARD)'"
	@echo "xdc         : $(XDC)"
	@echo "chipdb      : $(CHIPDB_PKG)  (die $(DIE))"
	@$(RUN) sh -c 'echo "PRJXRAY_DB_DIR   = $$PRJXRAY_DB_DIR"; \
	                echo "NEXTPNR_XILINX_DIR= $$NEXTPNR_XILINX_DIR"'
	@echo "== herramientas"
	-@$(RUN) yosys -V
	-@$(RUN) ghdl --version | head -1
	-@$(RUN) nextpnr-himbaechel --help 2>&1 | head -1
	-@$(RUN) openFPGALoader -V
	@echo "== placa conectada"
	-@$(RUN) openFPGALoader --detect 2>&1 | tail -3

$(BUILD):
	@mkdir -p $(BUILD)

# --- Limpieza ---------------------------------------------------------------
.PHONY: clean
clean:
	rm -rf $(BUILD)

# El chipdb pesa decenas de MB y solo depende de la placa, asi que `clean`
# no lo borra. Para tirarlo todo menos el entorno: make distclean
.PHONY: distclean
distclean: clean
	rm -f $(CHIPDB_PKG) $(CHIPDB_DIE)
