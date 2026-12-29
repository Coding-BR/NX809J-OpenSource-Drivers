obj-m += mdt_loader.o
mdt_loader-y := drivers/soc/qcom/mdt_loader.o
ccflags-y += -DCONFIG_QCOM_MDT_LOADER=1 -I$(src)/include -include $(src)/include/linux/firmware/qcom/qcom_scm.h -include $(src)/include/linux/soc/qcom/mdt_loader.h
