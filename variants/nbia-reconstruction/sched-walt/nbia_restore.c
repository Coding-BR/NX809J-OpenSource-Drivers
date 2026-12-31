// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kthread.h>
#include <linux/pid.h>
#include <linux/printk.h>
#include <linux/sched.h>
#include <linux/sched/task.h>
#include <linux/slab.h>
#include "nbia_affinity.h"
#include "nbia_migrate.h"
#include "nbia_scp_controls.h"
#include "nbia_restore.h"
#include "nbia_task.h"

struct nbia_restore_args {
	pid_t pid;
	int static_prio;
	struct kthread_work work;
};

static_assert(offsetof(struct nbia_restore_args, work) == 8);
static_assert(sizeof(struct nbia_restore_args) == 48);

void restore_task_to_cfs_work(struct kthread_work *work)
{
	struct nbia_restore_args *args;
	struct task_struct *task;
	struct pid *pid;

	if ((unsigned long)work == offsetof(struct nbia_restore_args, work)) {
		printk(KERN_INFO "[restore_task_to_cfs_work] restore_ts_cfs_data is null!\n");
		return;
	}
	args = container_of(work, struct nbia_restore_args, work);
	if ((u32)(args->static_prio - 141U) <= 0xffffffd7U) {
		printk(KERN_INFO "[restore_task_to_cfs_work] thread priority value invalid!\n");
		goto out;
	}
	rcu_read_lock();
	pid = find_vpid(args->pid);
	task = get_pid_task(pid, PIDTYPE_PID);
	rcu_read_unlock();
	if (!task) {
		if (READ_ONCE(scp_udata[0x108]))
			printk(KERN_INFO "[restore_task_to_cfs_work] %d task_struct not found!\n", args->pid);
		goto out;
	}
	if (READ_ONCE(scp_udata[0x108]))
		printk(KERN_INFO "[restore_task_to_cfs_work] target_task:%d sched_class:%d \n",
		       args->pid, task->policy);
	sched_set_normal(task, args->static_prio - 120);
	if (READ_ONCE(scp_udata[0x108]) == 1)
		printk(KERN_INFO "[restore_task_to_cfs_work] sched_set_normal set success target_task:%d sched_class:%d \n",
		       args->pid, task->policy);
	put_task_struct(task);
out:
	kfree(args);
}

noinline void q_restore_cfs_task(pid_t pid, int static_prio)
{
	struct nbia_restore_args *args;
	bool running, queued;

	args = kzalloc(sizeof(*args), GFP_ATOMIC);
	if (!args) {
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[q_restore_cfs_task]----restore_ts_cfs_data kzalloc failed! task:%d\n", pid);
		return;
	}
	args->pid = pid;
	args->static_prio = static_prio;
	kthread_init_work(&args->work, restore_task_to_cfs_work);
	queued = nbia_queue_work(&args->work, &running);
	if (!queued) {
		if (running && READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[q_restore_cfs_task]----queue work failed! task:%d\n", pid);
		kfree(args);
		return;
	}
	if (READ_ONCE(scp_udata[0x108]) == 1)
		printk(KERN_INFO "[q_restore_cfs_task]----queue work success! task:%d\n", pid);
}

void check_scpt_child_state(struct task_struct *task)
{
	struct nbia_task_state *state = nbia_task_state(current);

	if (!task || state->eligible != 1 || state->queued != 1 ||
	    (unsigned int)(task->policy - 3) < 0xfffffffeU ||
	    (unsigned int)(current->policy - 3) < 0xfffffffeU)
		return;
	q_restore_cfs_task(task->pid, state->static_prio);
	if (READ_ONCE(scp_udata[0x108]) == 1)
		printk(KERN_INFO "[check_scpt_child_state]----creator_pid:%d child task:%d, child comm:%s\n",
		       current->pid, task->pid, task->comm);
}
