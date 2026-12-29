# SPDX-License-Identifier: GPL-2.0-only
obj-m += qseecom_proxy.o
qseecom_proxy-y := drivers/misc/qseecom_proxy.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/misc -DCONFIG_QSEECOM_PROXY=1
