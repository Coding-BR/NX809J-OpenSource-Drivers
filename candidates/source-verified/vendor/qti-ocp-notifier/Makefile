obj-m += qti-ocp-notifier.o
qti-ocp-notifier-y := drivers/regulator/qti-ocp-notifier.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/regulator -I$(src)/drivers/regulator -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_STATS=1
