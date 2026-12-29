obj-m += qcom-scm.o
qcom-scm-y := drivers/firmware/qcom/qcom_scm-legacy.o drivers/firmware/qcom/qcom_scm-smc.o drivers/firmware/qcom/qcom_scm.o drivers/firmware/qcom/qtee_shmbridge.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(src)/drivers/firmware/qcom -DCONFIG_QCOM_SCM=1 -DCONFIG_QCOM_TZMEM=1 -DCONFIG_QTEE_SHM_BRIDGE=1 -DCONFIG_QCOM_TZMEM_MODE_SHMBRIDGE=1 -Wno-error=visibility -Wno-error=macro-redefined -include $(src)/include/linux/firmware/qcom/qcom_scm.h
ccflags-y += -Wno-error=shift-count-overflow

ccflags-y += -DCONFIG_QCOM_SCM_MODULE=1 -DCONFIG_GH_RM_DRV=1
