obj-m += pmic-pon-log.o
pmic-pon-log-y := drivers/soc/qcom/pmic-pon-log.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/arch/arm64/include -I$(src)/drivers/soc/qcom -I$(srctree) -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_PMIC_PON_LOG=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_NVMEM=1
