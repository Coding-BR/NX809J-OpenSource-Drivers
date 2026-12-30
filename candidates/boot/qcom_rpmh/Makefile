obj-m += qcom_rpmh.o
qcom_rpmh-y := drivers/soc/qcom/rpmh-rsc.o drivers/soc/qcom/rpmh.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/drivers/soc/qcom -I$(srctree) -Wno-error=visibility -DCONFIG_QCOM_RPMH=1 -DCONFIG_QCOM_COMMAND_DB=1
ccflags-y += -DCONFIG_QCOM_RPMH_TIMEOUT=5000 -DCONFIG_IPC_LOGGING=1
ccflags-y += -include $(src)/include/soc/qcom/cmd-db.h -include $(src)/include/dt-bindings/soc/qcom,rpmh-rsc.h
ccflags-y += -DCONFIG_QCOM_CRM_V2=1
