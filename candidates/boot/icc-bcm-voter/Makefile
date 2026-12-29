obj-m += icc-bcm-voter.o
icc-bcm-voter-y := drivers/interconnect/qcom/bcm-voter.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/drivers/interconnect/qcom -I$(srctree) -Wno-error=visibility -DCONFIG_QCOM_COMMAND_DB=1 -DCONFIG_QCOM_RPMH=1 -DCONFIG_QCOM_CRM_V2=1 -include $(src)/include/soc/qcom/cmd-db.h
