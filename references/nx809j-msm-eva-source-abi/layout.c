// SPDX-License-Identifier: GPL-2.0-only
#include <linux/stddef.h>
#include "msm_cvp_internal.h"
#include "msm_cvp_debug.h"

const unsigned long nx_layout_drv_core = offsetof(struct msm_cvp_drv, cvp_core);
const unsigned long nx_layout_boot = MSM_CVP_BOOT;
const unsigned long nx_layout_core_size = sizeof(struct msm_cvp_core);
const unsigned long nx_layout_core_instances = offsetof(struct msm_cvp_core, instances);
const unsigned long nx_layout_max_inst = offsetof(struct msm_cvp_core, resources.max_inst_count);
const unsigned long nx_layout_max_secure = offsetof(struct msm_cvp_core, resources.max_secure_inst_count);
const unsigned long nx_layout_max_supported = MAX_SUPPORTED_INSTANCES;
