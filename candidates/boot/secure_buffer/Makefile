obj-m += secure_buffer.o
secure_buffer-y := drivers/soc/qcom/secure_buffer.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -include $(src)/include/linux/firmware/qcom/qcom_scm.h -DCONFIG_QCOM_SCM_MODULE=1 -DCONFIG_GH_RM_DRV=1
ccflags-y += -DCONFIG_QCOM_SECURE_BUFFER=1 -Wno-error=shift-count-overflow
