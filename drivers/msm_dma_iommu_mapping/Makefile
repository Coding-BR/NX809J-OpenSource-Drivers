# SPDX-License-Identifier: GPL-2.0-only
obj-m += msm_dma_iommu_mapping.o
msm_dma_iommu_mapping-y := drivers/iommu/msm_dma_iommu_mapping.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/iommu -DCONFIG_QCOM_LAZY_MAPPING=1
