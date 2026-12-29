obj-m += debugcc-canoe.o
debugcc-canoe-y := drivers/clk/qcom/debugcc-canoe.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/drivers/clk/qcom -I$(srctree) -Wno-error=visibility
ccflags-y += -DCONFIG_COMMON_CLK_QCOM=1 -DCONFIG_QCOM_GDSC=1 -DCONFIG_INTERCONNECT_CLK=1 -DCONFIG_QCOM_CRM_V2=1
