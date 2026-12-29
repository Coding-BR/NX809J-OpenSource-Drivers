obj-m += mem-prot.o
mem-prot-y := drivers/soc/qcom/mem-prot.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -DCONFIG_MEM_PROT=1
