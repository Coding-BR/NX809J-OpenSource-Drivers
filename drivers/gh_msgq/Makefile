# SPDX-License-Identifier: GPL-2.0-only
obj-m += gh_msgq.o
gh_msgq-y := drivers/virt/gunyah/gh_msgq.o
ccflags-y += -DCONFIG_QTVM_WITH_AVF=1 -DCONFIG_GH_MSGQ=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_QTI_SMMU_PROXY=1
ccflags-y += -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/virt/gunyah
