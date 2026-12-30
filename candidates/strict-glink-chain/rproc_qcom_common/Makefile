obj-m += rproc_qcom_common.o
rproc_qcom_common-y := qcom_common.o qcom_tracepoints.o
ccflags-y += -I$(src)/include -I$(src) -I$(srctree) -I$(srctree)/drivers/remoteproc -DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1
