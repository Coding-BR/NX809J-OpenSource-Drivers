obj-m += qcom_cpu_vendor_hooks.o
qcom_cpu_vendor_hooks-y := drivers/soc/qcom/qcom_cpu_vendor_hooks.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/dma-buf/heaps -I$(src)/drivers/soc/qcom/mem_buf -I$(src)/drivers/soc/qcom -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_CPU_VENDOR_HOOKS_MODULE=1 -DCONFIG_QCOM_DEBUG_SYMBOL=1
