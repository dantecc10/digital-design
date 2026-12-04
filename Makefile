# ============================================================================
# Diseno Digital - Makefile raiz
# ============================================================================
#
# Atajos para no tener que acordarse de los objetivos de cada practica.
#
#     make doctor      comprueba que el entorno esta bien
#     make setup       instala/verifica el entorno una sola vez
#     make shell       abre un shell con el toolchain dentro
#     make list        lista practicas y testbenches descubiertos
#     make test        simula todos los testbenches (regresion)
#     make sim         simula un testbench: make sim P=p06_multiplexor TB=mux_tb.vhd
#     make ejemplo     genera el bitstream del ejemplo de referencia
#     make practica    crea el esqueleto de una practica nueva
#     make web         levanta el simulador visual (http://localhost:8000)
#     make web-test    comprueba la API del simulador visual
#     make esquema     regenera el esquematico del proyecto 74LS + ESP32
#     make esquema-protoboard  regenera el mapa fisico tipo Tinkercad
#     make pasos       regenera los 7 diagramas progresivos de montaje
#     make clean       limpia los artefactos de compilacion
# ============================================================================

SHELL := /bin/bash
REPO_ROOT := $(CURDIR)
RUN := tools/env/run.sh
PRACTICAS := $(wildcard practicas/*)

.DEFAULT_GOAL := ayuda

.PHONY: ayuda
ayuda:
	@echo "Diseno Digital - entorno libre (GHDL + Yosys + nextpnr-xilinx)"
	@echo
	@echo "  make doctor      comprobar el entorno y la placa conectada"
	@echo "  make setup       instalar/verificar el entorno (una vez)"
	@echo "  make shell       shell con todas las herramientas dentro"
	@echo "  make list        listar practicas y testbenches"
	@echo "  make test        regresion de todos los testbenches"
	@echo "  make sim         simular uno: make sim P=<practica> TB=<tb>.vhd"
	@echo "  make ejemplo     bitstream de practicas/ejemplo_contador"
	@echo "  make web         simulador visual en http://localhost:8000"
	@echo "  make web-test    comprobar la API del simulador visual"
	@echo "  make esquema     regenerar el esquematico del proyecto 74LS + ESP32"
	@echo "  make esquema-protoboard  regenerar el mapa fisico tipo Tinkercad"
	@echo "  make pasos       regenerar los 7 diagramas progresivos de montaje"
	@echo "  make practica    crear practicas/$(NUEVA)"
	@echo "  make clean       borrar los artefactos de compilacion"
	@echo
	@echo "  Practicas: $(notdir $(PRACTICAS))"
	@echo "  Para entrar en una:  cd practicas/<practica> && make doctor"

# --- Diagnostico ------------------------------------------------------------
.PHONY: doctor
doctor:
	@$(RUN) sh -c 'echo "== herramientas"; \
	  yosys -V; \
	  ghdl --version | head -1; \
	  nextpnr-himbaechel --help 2>&1 | head -1; \
	  fasm2frames --help 2>&1 | head -1; \
	  openFPGALoader -V; \
	  echo; echo "== placa"; \
	  openFPGALoader --detect 2>&1 | tail -4 || echo "no se detecta ninguna placa"'
	@echo
	@echo "== repositorio"
	@printf '  %-16s %s\n' XDC constraints/nexys4ddr-master.xdc
	@printf '  %-16s %s\n' "señales" "$$(grep -c 'set_property' constraints/nexys4ddr-master.xdc)"
	@printf '  %-16s %s\n' "chipdb" "$$(ls chipdb/*.bin 2>/dev/null | head -1 || echo 'aun no generado (make lo hace solo)')"

# --- Preparacion del entorno ------------------------------------------------
.PHONY: setup
setup:
	@bash tools/setup/bootstrap-openxc7.sh
	@$(MAKE) --no-print-directory doctor

# --- Inventario -------------------------------------------------------------
.PHONY: list
list:
	@for d in $(PRACTICAS); do \
	  echo "$${d#practicas/}:"; \
	  for f in $$d/*_tb.vhd; do \
	    if [ -e "$$f" ]; then echo "    testbench  $$(basename $$f)"; fi; \
	  done; \
	  if [ -e "$$d/practica.json" ]; then echo "    manifiesto practica.json"; fi; \
	done; \
	true

# --- Shell ------------------------------------------------------------------
.PHONY: shell
shell:
	@$(RUN)

# --- Tests ------------------------------------------------------------------
.PHONY: test
test:
	@tools/ci/simular.sh

.PHONY: test-json
test-json:
	@tools/ci/simular.sh --json informe-simulacion.json

# --- Simular un testbench concreto -----------------------------------------
# Uso: make sim P=p06_multiplexor TB=mux_tb.vhd SIM_ARGS="-gANCHO=8"
P ?=
TB ?=
.PHONY: sim
sim:
	@if [ -z "$(P)" ] || [ -z "$(TB)" ]; then \
	  echo "Uso: make sim P=<practica> TB=<archivo_tb>.vhd"; exit 2; \
	fi
	@$(MAKE) --no-print-directory -C practicas/$(P) sim TB=$(TB) FORCE_SIM=1

# --- Ejemplo ----------------------------------------------------------------
.PHONY: ejemplo
ejemplo:
	@$(MAKE) --no-print-directory -C practicas/ejemplo_contador

# --- Simulador visual -------------------------------------------------------
.PHONY: web
web:
	@$(MAKE) --no-print-directory -C web dev

.PHONY: web-test
web-test:
	@$(MAKE) --no-print-directory -C web test

# --- Esquematico del proyecto (decodificador BCD -> 7 segmentos) ------------
INKSCAPE ?= inkscape
.PHONY: esquema
esquema:
	@python3 project/generar_esquematico.py
	@command -v $(INKSCAPE) >/dev/null 2>&1 || { echo "falta inkscape para rasterizar el esquematico"; exit 1; }
	@$(INKSCAPE) project/esquematico_conexiones.svg \
	    --export-filename=project/esquematico_conexiones.png --export-width=1920 >/dev/null 2>&1
	@python3 project/verificar_decodificador.py
	@echo "Esquematico regenerado: project/esquematico_conexiones.{svg,png}"

# --- Mapa fisico de protoboard (vista tipo Tinkercad) ----------------------
.PHONY: esquema-protoboard
esquema-protoboard:
	@python3 project/generar_mapa_protoboard.py
	@command -v $(INKSCAPE) >/dev/null 2>&1 || { echo "falta inkscape para rasterizar el mapa"; exit 1; }
	@$(INKSCAPE) project/mapa_protoboard.svg \
	    --export-filename=project/mapa_protoboard.png --export-width=3582 >/dev/null 2>&1
	@echo "Mapa fisico regenerado: project/mapa_protoboard.{svg,png}"

# --- Diagramas progresivos de montaje (7 pasos) ----------------------------
.PHONY: pasos
pasos:
	@python3 project/generar_pasos.py
	@echo "Pasos regenerados en project/pasos/ · Guia: project/assembling-guide.md"

# --- Plantilla de practica nueva -------------------------------------------
NUEVA ?= p01_nombre
.PHONY: practica
practica:
	@mkdir -p practicas/$(NUEVA)
	@printf 'PROJECT := %s\n\nREPO_ROOT := $$(abspath $$(dir $$(lastword $$(MAKEFILE_LIST)))/../..)\n\ninclude $$(REPO_ROOT)/flow/nexys4ddr.mk\n' "$(NUEVA)" > practicas/$(NUEVA)/Makefile
	@printf 'library ieee;\nuse ieee.std_logic_1164.all;\nuse ieee.numeric_std.all;\n\nentity %s is\n    port (\n        CLK100MHZ : in  std_logic;\n        LED       : out std_logic_vector(15 downto 0)\n    );\nend entity;\n\narchitecture rtl of %s is\nbegin\nend architecture;\n' "$(NUEVA)" "$(NUEVA)" > practicas/$(NUEVA)/$(NUEVA).vhd
	@printf 'library ieee;\nuse ieee.std_logic_1164.all;\nuse ieee.numeric_std.all;\n\nentity %s_tb is\nend entity;\n\narchitecture tb of %s_tb is\n    signal clk : std_logic := %s0%s;\nbegin\n    clk <= not clk after 5 ns;\n    report "TODO: escribir el testbench" severity note;\n    std.env.stop;\n    wait;\nend architecture;\n' "$(NUEVA)" "$(NUEVA)" "'" "'" > practicas/$(NUEVA)/$(NUEVA)_tb.vhd
	@echo "Creada practicas/$(NUEVA) con $(NUEVA).vhd, $(NUEVA)_tb.vhd y Makefile"
	@echo "Los nombres de puerto deben existir en constraints/nexys4ddr-master.xdc"

# --- Limpieza ---------------------------------------------------------------
.PHONY: clean
clean:
	@for d in $(PRACTICAS); do $(MAKE) --no-print-directory -C $$d clean; done
	@echo "Limpio"
