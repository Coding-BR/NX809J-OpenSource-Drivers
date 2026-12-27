# Offline builds only.
obj-m := $(MODULE).o
ccflags-y += -I$(src)/include -I$(src)/private -I$(srctree) $(addprefix -D,$(DEFINES))
ifeq ($(CORESIGHT_PREINCLUDE),1)
ccflags-y += -include $(src)/private/coresight-trace-id.h -include $(src)/include/linux/coresight.h
endif
ifeq ($(MODULE),coresight-qmi)
ccflags-y += -include $(src)/private/qmi-legacy.h
endif
ifeq ($(MODULE),coresight-stm)
ccflags-y += -I$(srctree)/drivers/hwtracing/coresight
endif
ifeq ($(MODULE),gh_ctrl)
ccflags-y += -I$(src)/include/linux/gunyah
endif
ifneq ($(filter gh_rm_booster gh_irq_lend,$(MODULE)),)
ccflags-y += -I$(src)/include/linux/gunyah
endif
