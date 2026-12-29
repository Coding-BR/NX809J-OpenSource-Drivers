obj-m += socinfo.o
socinfo-y := drivers/soc/qcom/socinfo.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -include $(src)/include/dt-bindings/arm/qcom,ids.h
ccflags-y += -include $(src)/include/linux/soc/qcom/socinfo.h
ccflags-y += -DCONFIG_QCOM_SOCINFO=1
