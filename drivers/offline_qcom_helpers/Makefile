# Offline reconstruction candidates only.
obj-m := $(MODULE).o
ccflags-y += -I$(src)/include -I$(src)/private
ifeq ($(MODULE),coresight-csr)
ccflags-y += -DCONFIG_CORESIGHT_CSR=1 -include $(src)/private/coresight-trace-id.h -include $(src)/include/linux/coresight.h
endif
ifeq ($(MODULE),cpu_mpam)
ccflags-y += -DCONFIG_SCHED_WALT=1 -DCONFIG_QTI_MPAM=1
endif
ifneq ($(filter dcc_v2 qcom_va_minidump,$(MODULE)),)
ccflags-y += -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_VA_MINIDUMP=1
endif
