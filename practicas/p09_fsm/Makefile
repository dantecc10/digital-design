# Practica 09 - Maquina de estados: detector de 1011 (Moore y Mealy)
#   make          genera el bitstream (top: detector_moore)
#   make sim      simula detector_secuencia_tb.vhd
#   make sim TOP=detector_mealy  genera el bitstream de la version Mealy
#   make sim SIM_ARGS="-gDIVISOR=5"  cambia el divisor

PROJECT := detector_moore
ADDITIONAL_SRCS := detector_mealy.vhd
STOP_TIME := 200us

REPO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)

include $(REPO_ROOT)/flow/nexys4ddr.mk
