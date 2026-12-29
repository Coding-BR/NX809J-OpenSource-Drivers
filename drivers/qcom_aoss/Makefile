obj-m += qcom_aoss.o
qcom_aoss-y := drivers/soc/qcom/qcom_aoss.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -Wno-error=ignored-attributes
ccflags-y += -DCONFIG_QCOM_AOSS_QMP=1
ccflags-y += -DCONFIG_IPC_LOGGING=1
