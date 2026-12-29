obj-m += rpmh-regulator.o
rpmh-regulator-y := drivers/regulator/rpmh-regulator.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -Wno-error=visibility
ccflags-y += -DCONFIG_QCOM_RPMH=1 -DCONFIG_QCOM_COMMAND_DB=1 -DCONFIG_IPC_LOGGING=1
ccflags-y += -DCONFIG_REGULATOR_PROXY_CONSUMER=1 -DCONFIG_REGULATOR_DEBUG_CONTROL=1
