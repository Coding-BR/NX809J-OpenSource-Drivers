obj-m += slc_perfmon.o
slc_perfmon-y := drivers/soc/qcom/slc_perfmon.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_QCOM_SCMI_CLIENT=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_AOSS_QMP=1
