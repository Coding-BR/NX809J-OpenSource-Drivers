obj-m += qcom_glink.o
qcom_glink-y := qcom_glink_memshare.o qcom_glink_native.o qcom_glink_ssr.o
ccflags-y += -I$(src)/include -I$(src) -I$(srctree) -I$(srctree)/drivers/rpmsg -DCONFIG_IPC_LOGGING=1 -DCONFIG_RPMSG_QCOM_GLINK=1
