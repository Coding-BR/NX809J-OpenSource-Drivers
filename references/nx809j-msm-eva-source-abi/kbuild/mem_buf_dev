obj-m += mem_buf_dev.o
mem_buf_dev-y := drivers/soc/qcom/mem_buf/mem-buf-dev.o drivers/soc/qcom/mem_buf/mem-buf-ids.o drivers/soc/qcom/mem_buf/mem_buf_dma_buf.o drivers/soc/qcom/mem_buf/mem-buf-dev-gh.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/drivers/soc/qcom/mem_buf -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_MEM_BUF_DEV=1 -DCONFIG_QCOM_MEM_BUF_DEV_GH=1 -DCONFIG_QCOM_SECURE_BUFFER=1 -DCONFIG_QCOM_SCM_MODULE=1 -DCONFIG_GH_RM_DRV=1 -include $(src)/include/linux/firmware/qcom/qcom_scm.h
ccflags-y += -I$(src)/drivers/soc/qcom/mem_buf -Wno-error=macro-redefined
ccflags-y += -DCONFIG_GH_MEM_NOTIFIER=1 -DCONFIG_GH_RM_HEAP_MANAGER=1
