obj-m += llcc_heuristics.o
llcc_heuristics-y := drivers/soc/qcom/llcc_heuristics.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_STATS=1
ccflags-y += -DCONFIG_QTI_QCOM_SCMI_CLIENT=1
