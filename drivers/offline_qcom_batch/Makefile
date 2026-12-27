# Offline builds only.
obj-m := $(MODULE).o
ccflags-y += -I$(src)/include -I$(src)/private -I$(srctree) $(addprefix -D,$(DEFINES))
ifeq ($(CORESIGHT_PREINCLUDE),1)
ccflags-y += -include $(src)/private/coresight-trace-id.h -include $(src)/include/linux/coresight.h
endif
