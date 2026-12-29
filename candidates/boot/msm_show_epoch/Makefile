obj-m += msm_show_epoch.o
msm_show_epoch-y := drivers/soc/qcom/msm_show_epoch.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/soc/qcom -I$(src)/drivers/soc/qcom -Wno-error=visibility -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_AOSS_QMP=1
ccflags-y += -DCONFIG_SHOW_SUSPEND_EPOCH_MODULE=1
