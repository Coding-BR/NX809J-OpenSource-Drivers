obj-m += boot_stats.o
boot_stats-y := drivers/soc/qcom/boot_stats.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1
