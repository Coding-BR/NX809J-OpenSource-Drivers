# SPDX-License-Identifier: GPL-2.0-only
obj-m += debug_symbol.o
debug_symbol-y := drivers/soc/qcom/debug_symbol.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -DCONFIG_QCOM_DEBUG_SYMBOL=1
