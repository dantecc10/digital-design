# Practica 08 - Registro de desplazamiento y contador mod-N
#   make          genera el bitstream
#   make sim      simula registro_contador_tb.vhd
#   make sim SIM_ARGS="-gDIVISOR=5 -gMODULO=8"  cambia generics

PROJECT := registro_contador
STOP_TIME := 200us

REPO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)

include $(REPO_ROOT)/flow/nexys4ddr.mk
