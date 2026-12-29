obj-m += spmi-pmic-arb.o
spmi-pmic-arb-y := drivers/spmi/spmi-pmic-arb.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/spmi -I$(src)/drivers/spmi -Wno-error=visibility
ccflags-y += -DCONFIG_SPMI_MSM_PMIC_ARB=1
