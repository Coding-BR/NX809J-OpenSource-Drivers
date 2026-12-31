# SPDX-License-Identifier: GPL-2.0-only
obj-m += gsim.o
gsim-y := gsi.o gsi_dbg.o gsihal/gsihal.o gsihal/gsihal_reg.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/gsihal -DGSI_TRACE_INCLUDE_PATH=.
