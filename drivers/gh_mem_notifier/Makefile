# SPDX-License-Identifier: GPL-2.0-only
obj-m += gh_mem_notifier.o
gh_mem_notifier-y := drivers/virt/gunyah/gh_mem_notifier.o
ccflags-y += -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/virt/gunyah
ccflags-y += -DCONFIG_GH_MEM_NOTIFIER=1 -DCONFIG_GH_RM_DRV=1
