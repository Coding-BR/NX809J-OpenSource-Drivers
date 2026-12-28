# SPDX-License-Identifier: GPL-2.0-only
obj-m += msm_hw_fence.o
msm_hw_fence-y := src/hw_fence_drv_debug.o src/hw_fence_drv_ipc.o src/hw_fence_drv_priv.o src/hw_fence_drv_utils.o src/msm_hw_fence.o
msm_hw_fence-$(CONFIG_DEBUG_FS) += src/hw_fence_ioctl.o
msm_hw_fence-y += src/msm_hw_fence_synx_translation.o src/hw_fence_drv_interop.o
