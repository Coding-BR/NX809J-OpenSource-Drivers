// SPDX-License-Identifier: GPL-2.0-only
/* Offline type probe. Never load this module. */
#include <linux/module.h>
#include <linux/srcu.h>
#include <linux/workqueue.h>
#include <linux/cgroup.h>
#include <linux/sched.h>
#include "binder_internal.h"

struct srcu_struct tracepoint_srcu;
EXPORT_SYMBOL_GPL(tracepoint_srcu);
struct workqueue_struct *system_wq;
EXPORT_SYMBOL(system_wq);

const unsigned long nx_offset_task_pid = offsetof(struct task_struct, pid);
const unsigned long nx_offset_task_real_cred = offsetof(struct task_struct, real_cred);
const unsigned long nx_offset_task_cgroups = offsetof(struct task_struct, cgroups);
const unsigned long nx_offset_cred_uid = offsetof(struct cred, uid);
const unsigned long nx_offset_css_dfl = offsetof(struct css_set, dfl_cgrp);
const unsigned long nx_offset_freezer_id = freezer_cgrp_id;
const unsigned long nx_offset_css_size = sizeof(struct cgroup_subsys_state);
const unsigned long nx_offset_cgroup_freeze = offsetof(struct cgroup, freezer.freeze);
const unsigned long nx_offset_binder_task = offsetof(struct binder_proc, tsk);
const unsigned long nx_offset_binder_space = offsetof(struct binder_proc, alloc.free_async_space);
const unsigned long nx_offset_binder_flags = offsetof(struct binder_transaction_data, flags);
MODULE_LICENSE("GPL");
