obj-m += crm-v2.o
crm-v2-y := drivers/soc/qcom/crm-v2.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/dma-buf/heaps -I$(src)/drivers/soc/qcom/mem_buf -I$(src)/drivers/soc/qcom -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_CRM_V2_MODULE=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_RPMH_TIMEOUT=5000
