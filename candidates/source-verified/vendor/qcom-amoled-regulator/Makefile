obj-m += qcom-amoled-regulator.o
qcom-amoled-regulator-y := drivers/regulator/qcom-amoled-regulator.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/regulator -I$(src)/drivers/regulator -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_STATS=1
ccflags-y += -DCONFIG_REGULATOR_DEBUG_CONTROL=1
