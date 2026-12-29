obj-m += qcom-pdc.o
qcom-pdc-y := drivers/irqchip/qcom-pdc.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/irqchip -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_PDC=1 -DCONFIG_IPC_LOGGING=1
