obj-m += gdsc-regulator.o
gdsc-regulator-y := drivers/clk/qcom/gdsc-regulator.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/dma-buf/heaps -I$(src)/drivers/soc/qcom/mem_buf -I$(src)/drivers/clk/qcom -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_GDSC_REGULATOR=1 -DCONFIG_REGULATOR_PROXY_CONSUMER=1 -DCONFIG_REGULATOR_DEBUG_CONTROL=1 -DCONFIG_QCOM_GDSC=1
