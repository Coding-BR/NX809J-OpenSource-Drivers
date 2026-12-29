obj-m += stub-regulator.o
stub-regulator-y := drivers/regulator/stub-regulator.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/regulator -I$(src)/drivers/regulator -Wno-error=visibility
ccflags-y += -I$(srctree) -DCONFIG_QCOM_MDT_LOADER=1
ccflags-y += -DCONFIG_REGULATOR_DEBUG_CONTROL=1
