obj-m += qti_btl.o
qti_btl-y := drivers/hwmon/qti_btl.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/hwmon -I$(src)/drivers/hwmon -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_QCOM_SCMI_CLIENT=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_AOSS_QMP=1
