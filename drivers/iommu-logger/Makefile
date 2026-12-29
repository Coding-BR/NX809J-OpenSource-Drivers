obj-m += iommu-logger.o
iommu-logger-y := drivers/iommu/iommu-logger.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/iommu -I$(src)/drivers/iommu -Wno-error=visibility -DCONFIG_QTI_IOMMU_SUPPORT=1
ccflags-y += -DCONFIG_IOMMU_IO_PGTABLE_FAST=1
