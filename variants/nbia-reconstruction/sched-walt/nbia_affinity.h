/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_AFFINITY_H
#define NX809J_NBIA_AFFINITY_H

#include <linux/types.h>

struct cpumask;
struct kthread_work;
struct task_struct;

bool change_allowed(bool allowed, const s32 *mask);
void change_affinity(pid_t pid, const u64 *mask, bool restore);
bool nbia_queue_work(struct kthread_work *work, bool *running);
int nbia_start_worker(void);
void nbia_stop_worker(void);
void q_affinity_work(pid_t pid, const s32 *mask);
void nbia_affinity_ctrl_work(struct kthread_work *work);
void nbia_sched_setaffinity_early(void *unused, struct task_struct *task,
				  const struct cpumask *mask, bool *handled);
int nbia_update_cpus_allowed(void *unused, struct task_struct *task,
			     const struct cpumask *allowed,
			     const struct cpumask *requested, int *ret);

#endif
