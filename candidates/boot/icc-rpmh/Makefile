obj-m += icc-rpmh.o
icc-rpmh-y := drivers/interconnect/qcom/icc-rpmh.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/interconnect/qcom -Wno-error=visibility
ccflags-y += -DCONFIG_QCOM_COMMAND_DB=1 -DCONFIG_QCOM_SOCINFO=1 -DCONFIG_QCOM_RPMH=1
