obj-m += qti_dynamic_hw_trip.o
qti_dynamic_hw_trip-y := drivers/thermal/qcom/qti_dynamic_hw_trip.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/thermal/qcom -I$(src)/drivers/thermal/qcom -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_STATS=1
ccflags-y += -DCONFIG_QTI_QCOM_SCMI_CLIENT=1
