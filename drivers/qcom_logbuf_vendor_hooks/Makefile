obj-m += qcom_logbuf_vendor_hooks.o
qcom_logbuf_vendor_hooks-y := drivers/soc/qcom/qcom_logbuf_vendor_hooks.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -I$(srctree) -DCONFIG_QCOM_MDT_LOADER=1
ccflags-y += -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_DEBUG_SYMBOL=1
