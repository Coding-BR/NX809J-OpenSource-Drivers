obj-m := $(MODULE).o
ccflags-y += -I$(src)/include -include $(src)/include/coresight-trace-id.h -include $(src)/include/linux/coresight.h
ccflags-y += -DCONFIG_CORESIGHT_QMI=1 -DCONFIG_CORESIGHT_CSR=1 -DCONFIG_CORESIGHT_SOURCE_ETM3X=1 -DCONFIG_USB_F_QDSS=1
