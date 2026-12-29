obj-m += msm_qmp.o
msm_qmp-y := drivers/mailbox/msm_qmp.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/dma-buf/heaps -I$(src)/drivers/soc/qcom/mem_buf -I$(src)/drivers/mailbox -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_MSM_QMP_MODULE=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_IPC_LOGGING=1
