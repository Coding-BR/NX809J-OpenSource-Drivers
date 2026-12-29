obj-m += pinctrl-msm.o
pinctrl-msm-y := drivers/pinctrl/qcom/pinctrl-msm.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -Wno-error=visibility
ccflags-y += -DCONFIG_PINCTRL_MSM=1 -DCONFIG_GPIOLIB_IRQCHIP=1 -DCONFIG_QCOM_SCM=1
