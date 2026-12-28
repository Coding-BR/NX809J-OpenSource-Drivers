# SPDX-License-Identifier: GPL-2.0-only
obj-m += icnss2.o
icnss2-y := main.o debug.o power.o genl.o qmi.o
ccflags-y += -I$(src)/include -I$(src)/inc -I$(src)/cnss_utils
ccflags-y += -DCONFIG_CNSS_OUT_OF_TREE=1 -DCONFIG_ICNSS2_QMI=1
ccflags-y += -DCONFIG_CNSS2_SSR_DRIVER_DUMP=1 -DCONFIG_WCNSS_MEM_PRE_ALLOC=1
ccflags-y += -DCONFIG_MSM_QMP=1 -DCONFIG_QCOM_RAMDUMP=1 -DCONFIG_IPC_LOGGING=1
ccflags-y += -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_SOCINFO=1 -DCONFIG_QCOM_AOSS_QMP=1
