obj-m += dcvs_fp.o
dcvs_fp-y := drivers/soc/qcom/dcvs/dcvs_fp.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -Wno-error=visibility
ccflags-y += -DCONFIG_QCOM_RPMH=1 -DCONFIG_QCOM_COMMAND_DB=1
ccflags-y += -DCONFIG_QCOM_DCVS=1 -DCONFIG_QCOM_DCVS_FP=1
