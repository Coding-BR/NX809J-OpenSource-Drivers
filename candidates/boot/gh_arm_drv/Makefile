obj-m += gh_arm_drv.o
gh_arm_drv-y := arch/arm64/gunyah/gh_arm.o arch/arm64/gunyah/irq.o arch/arm64/gunyah/reset.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/include/linux/gunyah -I$(srctree)/include/linux/gunyah -I$(srctree) -I$(src)/drivers/virt/gunyah -I$(src)/arch/arm64/gunyah -DCONFIG_GH_RM_DRV_MODULE=1 -DCONFIG_GH_ARM64_DRV_MODULE=1 -DCONFIG_GH_MSGQ_MODULE=1 -DCONFIG_GH_DBL_MODULE=1 -DCONFIG_QCOM_SCM_MODULE=1 -Wno-error=visibility
