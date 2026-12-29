obj-m += qcom-i2c-pmic.o
qcom-i2c-pmic-y := drivers/mfd/qcom-i2c-pmic.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/mfd -I$(src)/drivers/mfd -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_STATS=1
ccflags-y += -DCONFIG_REGMAP_QTI_DEBUGFS=1
