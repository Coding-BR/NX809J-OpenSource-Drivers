obj-m += memory_dump_v2.o
memory_dump_v2-y := drivers/soc/qcom/memory_dump_v2.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/dma-buf/heaps -I$(src)/drivers/soc/qcom/mem_buf -I$(src)/drivers/soc/qcom -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_MEMORY_DUMP_V2_MODULE=1 -DCONFIG_QCOM_SCM=1 -DCONFIG_QCOM_MINIDUMP=1 -include $(src)/include/linux/firmware/qcom/qcom_scm.h
