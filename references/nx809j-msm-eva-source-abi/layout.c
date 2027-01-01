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
const unsigned long nx_layout_inst_size = sizeof(struct msm_cvp_inst);
const unsigned long nx_layout_inst_list = offsetof(struct msm_cvp_inst, list);
const unsigned long nx_layout_inst_core = offsetof(struct msm_cvp_inst, core);
const unsigned long nx_layout_inst_session = offsetof(struct msm_cvp_inst, session_type);
const unsigned long nx_layout_inst_state = offsetof(struct msm_cvp_inst, state);
const unsigned long nx_layout_inst_kref = offsetof(struct msm_cvp_inst, kref);
const unsigned long nx_layout_inst_qos = offsetof(struct msm_cvp_inst, pm_qos_latency);
const unsigned long nx_layout_core_qos = offsetof(struct msm_cvp_core, resources.pm_qos.latency_us);
const unsigned long nx_layout_inst_name = offsetof(struct msm_cvp_inst, proc_name);
const unsigned long nx_layout_name_len = TASK_COMM_LEN;
const unsigned long nx_layout_task_size = sizeof(struct task_struct);
const unsigned long nx_layout_task_comm = offsetof(struct task_struct, comm);
const unsigned long nx_layout_task_pid = offsetof(struct task_struct, pid);
const unsigned long nx_layout_task_tgid = offsetof(struct task_struct, tgid);
const unsigned long nx_layout_inst_state_initial = MSM_CVP_CORE_UNINIT_DONE;
