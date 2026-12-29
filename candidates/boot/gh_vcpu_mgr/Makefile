obj-m += gh_vcpu_mgr.o
gh_vcpu_mgr-y := drivers/virt/gunyah/gh_vcpu_mgr.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/virt/gunyah -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_GH_RM_DRV=1 -DCONFIG_GH_VCPU_MGR=1
