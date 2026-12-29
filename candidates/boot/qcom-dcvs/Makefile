obj-m += qcom-dcvs.o
qcom-dcvs-y := drivers/soc/qcom/dcvs/dcvs.o drivers/soc/qcom/dcvs/dcvs_epss.o drivers/soc/qcom/dcvs/dcvs_icc.o drivers/soc/qcom/dcvs/trace-dcvs.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/drivers/soc/qcom/dcvs -I$(srctree) -Wno-error=visibility
ccflags-y += -DCONFIG_QCOM_RPMH=1 -DCONFIG_QCOM_COMMAND_DB=1 -DCONFIG_QCOM_DCVS=1 -DCONFIG_QCOM_DCVS_FP=1
