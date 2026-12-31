/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_SCP_WORK_H
#define NX809J_NBIA_SCP_WORK_H

struct kthread_work;
struct task_struct;

void scp_work(struct kthread_work *work);
void q_scp_work(struct task_struct *creator, struct task_struct *task);
void nbia_android_rvh_wakeup_success(struct task_struct *creator, struct task_struct *task);

#endif
