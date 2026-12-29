obj-m += gic_intr_routing.o
gic_intr_routing-y := drivers/soc/qcom/gic_intr_routing.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -include $(src)/include/linux/firmware/qcom/qcom_scm.h
ccflags-y += -Wno-macro-redefined
