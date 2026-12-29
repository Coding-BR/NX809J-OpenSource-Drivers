obj-m += debug-regulator.o
debug-regulator-y := drivers/regulator/debug-regulator.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/regulator -I$(src)/drivers/regulator -Wno-error=visibility -DCONFIG_REGULATOR_DEBUG_CONTROL=1
