obj-m += gh_rm_heap_manager.o
gh_rm_heap_manager-y := drivers/virt/gunyah/gh_rm_heap_manager.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/include/linux -I$(src)/drivers/virt/gunyah -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow
ccflags-y += -DCONFIG_GH_RM_HEAP_MANAGER=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_QCOM_SECURE_BUFFER=1 -DCONFIG_QCOM_SCM_MODULE=1 -include $(src)/include/linux/firmware/qcom/qcom_scm.h
ccflags-y += -Wno-error=macro-redefined
ccflags-y += -DCONFIG_MEM_PROT=1
