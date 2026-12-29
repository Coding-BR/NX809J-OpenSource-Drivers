obj-m += qcom-spmi-pmic.o
qcom-spmi-pmic-y := drivers/mfd/qcom-spmi-pmic.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/mfd -I$(src)/drivers/mfd -Wno-error=visibility
ccflags-y += -DCONFIG_REGMAP_QTI_DEBUGFS=1
