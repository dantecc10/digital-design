# Practica 07 - Flip-flops D, JK y T
#   make          genera el bitstream
#   make sim      simula banco_ff_tb.vhd
#   make sim SIM_ARGS="-gDIVISOR=5"   cambia el divisor desde la linea de comandos

PROJECT := banco_ff
STOP_TIME := 100us

REPO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)

include $(REPO_ROOT)/flow/nexys4ddr.mk
