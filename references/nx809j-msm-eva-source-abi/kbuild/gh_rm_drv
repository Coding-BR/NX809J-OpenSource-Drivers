obj-m += gh_rm_drv.o
gh_rm_drv-y := drivers/virt/gunyah/gh_rm_core.o drivers/virt/gunyah/gh_rm_iface.o
ccflags-y += -I$(src) -I$(src)/arch/arm64/include -I$(src)/include -I$(src)/include/linux/gunyah -I$(srctree)/include/linux/gunyah -I$(srctree) -I$(src)/drivers/virt/gunyah -I$(src)/arch/arm64/gunyah -DCONFIG_GH_RM_DRV_MODULE=1 -DCONFIG_GH_ARM64_DRV_MODULE=1 -DCONFIG_GH_MSGQ_MODULE=1 -DCONFIG_GH_DBL_MODULE=1 -DCONFIG_QCOM_SCM_MODULE=1 -Wno-error=visibility

ccflags-y += -include $(src)/include/linux/firmware/qcom/qcom_scm.h

ccflags-y += -DCONFIG_QTVM_WITH_AVF=1 -Wno-error=unused-variable
