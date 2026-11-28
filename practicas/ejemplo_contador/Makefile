# ============================================================================
# Practica de referencia: contador decimal multiplexado
# ============================================================================
#
#     make            genera el bitstream
#     make sim        simula contador_7seg_tb
#     make sim TB=bcd7seg_tb.vhd    simula la tabla del decodificador
#     make wave       abre GTKWave
#     make program    graba el .bit en la Nexys 4 DDR
#     make doctor     comprueba el entorno
#
# Ver flow/nexys4ddr.mk para el flujo completo.
# ============================================================================

PROJECT := contador_7seg

# El decodificador va en un paquete aparte: se reutiliza en cualquier otra
# practica que ALSO un 7-segmentos.
ADDITIONAL_SRCS := util_7seg.vhd

# Este Makefile vive en practicas/<practica>/, asi que la raiz del repositorio
# esta dos niveles arriba. Hay que resolverlo ANTES de incluir el flujo comun.
REPO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)

# El testbench del contador instancia el DUT con un divisor de 4 ciclos, asi
# que la simulacion entera dura poco mas de 2 us. 10 us deja margen de sobra.
STOP_TIME := 10us

# El target sim depende del sello $(BUILD)/.ghdl-$(TB_TOP); STOP_TIME se fija
# aqui, antes de incluir el flujo, para que lo herede cualquier objetivo.
include $(REPO_ROOT)/flow/nexys4ddr.mk
