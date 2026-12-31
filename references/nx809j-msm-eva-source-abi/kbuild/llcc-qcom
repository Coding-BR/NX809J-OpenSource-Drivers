obj-m += llcc-qcom.o
llcc-qcom-y := drivers/soc/qcom/llcc-qcom.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y +=  -include $(src)/include/linux/soc/qcom/llcc-qcom.h
ccflags-y += -DCONFIG_QCOM_LLCC=1
