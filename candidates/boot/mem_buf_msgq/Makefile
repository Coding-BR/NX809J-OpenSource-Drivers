obj-m += mem_buf_msgq.o
mem_buf_msgq-y := drivers/soc/qcom/mem_buf/mem-buf-msgq.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/soc/qcom/mem_buf -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_MEM_BUF_DEV=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_QCOM_MEM_BUF_MSGQ=1 -DCONFIG_GH_MSGQ=1 -DCONFIG_QTVM_WITH_AVF=1
