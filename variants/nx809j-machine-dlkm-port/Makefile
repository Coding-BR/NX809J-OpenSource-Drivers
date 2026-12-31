# SPDX-License-Identifier: GPL-2.0-only
# Offline diagnostic build. NX809J_ROOT points at the repository root.
ifndef NX809J_ROOT
$(error Set NX809J_ROOT to the repository root)
endif
obj-m += machine_dlkm.o
machine_dlkm-y := asoc/audio_machine.o asoc/msm_common.o
ccflags-y += -I$(src)/include -I$(src)/asoc
ccflags-y += -I$(NX809J_ROOT)/drivers/socinfo/include
ccflags-y += -I$(NX809J_ROOT)/drivers/mbhc_dlkm/include/uapi/audio
ccflags-y += -I$(NX809J_ROOT)/drivers/wcd-usbss-i2c/include
# Diagnostic selection inferred from stock imports. Review before integration.
ccflags-y += -DCONFIG_AUDIO_BTFM_PROXY=1 -DCONFIG_QCOM_WCD_USBSS_I2C=1
ccflags-y += -DCONFIG_SND_SOC_LPASS_CDC=1 -DCONFIG_MSM_CDC_PINCTRL=1
ccflags-y += -DCONFIG_SND_EVENT=1 -DCONFIG_DIGITAL_CDC_RSC_MGR=1
ccflags-y += -DCONFIG_SND_SOC_WCD9378=1 -DCONFIG_SND_SOC_WCD939X=1
ccflags-y += -DCONFIG_SND_SOC_WSA883X=1 -DCONFIG_SND_SOC_WSA884X=1
ccflags-y += -DCONFIG_QCOM_SOCINFO=1
ccflags-y += -ffile-prefix-map=$(src)=nx809j-machine
