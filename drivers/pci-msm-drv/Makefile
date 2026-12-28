obj-m += pci-msm-drv.o
pci-msm-drv-y := pci-msm.o pci-msm-msi.o
ccflags-y += -I$(src)/include -I$(srctree)
ccflags-y += -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_PCIE_PDC=1
ccflags-y += -DCONFIG_PCI_MSM=1
ccflags-y += -DCONFIG_QCOM_CRM_V2=1
