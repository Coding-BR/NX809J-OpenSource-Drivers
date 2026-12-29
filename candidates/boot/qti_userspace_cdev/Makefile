obj-m += qti_userspace_cdev.o
qti_userspace_cdev-y := drivers/thermal/qcom/qti_userspace_cdev.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/thermal/qcom -I$(src)/drivers/thermal/qcom -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1
