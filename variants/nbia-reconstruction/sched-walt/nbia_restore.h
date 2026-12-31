/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_RESTORE_H
#define NX809J_NBIA_RESTORE_H

#include <linux/types.h>

struct kthread_work;
struct task_struct;

void q_restore_cfs_task(pid_t pid, int static_prio);
void restore_task_to_cfs_work(struct kthread_work *work);
void check_scpt_child_state(struct task_struct *task);

#endif
