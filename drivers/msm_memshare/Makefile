obj-m := msm_memshare.o
ccflags-y += -I$(src)/include -I$(srctree)
# The base kernel's header has the same guard but lacks the memory-entry API.
ccflags-y += -include $(src)/include/linux/rpmsg/qcom_glink.h
