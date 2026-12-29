obj-m += reboot-mode.o
reboot-mode-y := drivers/power/reset/reboot-mode.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/power/reset -I$(src)/drivers/power/reset -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1
