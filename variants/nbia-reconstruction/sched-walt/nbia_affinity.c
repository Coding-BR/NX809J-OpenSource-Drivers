// SPDX-License-Identifier: GPL-2.0-only
#include <linux/cpu.h>
#include <linux/cpumask.h>
#include <linux/err.h>
#include <linux/kthread.h>
#include <linux/mutex.h>
#include <linux/pid.h>
#include <linux/printk.h>
#include <linux/sched.h>
#include <linux/sched/task.h>
#include <linux/slab.h>
#include <linux/spinlock.h>
#include <linux/unaligned.h>
#include "nbia_affinity.h"
#include "nbia_boost.h"
#include "nbia_task.h"

struct nbia_affinity_args {
	pid_t pid;
	u64 mask;
	struct kthread_work work;
};

static struct kthread_worker nbia_worker;
static struct task_struct *nbia_thread;
static bool nbia_worker_running;
static DEFINE_RAW_SPINLOCK(nbia_worker_lock);
static DEFINE_MUTEX(nbia_store_lock);

static_assert(offsetof(struct nbia_affinity_args, mask) == 8);
static_assert(offsetof(struct nbia_affinity_args, work) == 16);
static_assert(sizeof(struct nbia_affinity_args) == 56);
static_assert(sizeof(cpumask_t) == sizeof(u64));

void nbia_affinity_ctrl_work(struct kthread_work *work)
{
	struct nbia_affinity_args *args = container_of(work, struct nbia_affinity_args, work);
	struct task_struct *task;
	struct pid *pid;
	int ret;

	mutex_lock(&nbia_store_lock);
	rcu_read_lock();
	pid = find_vpid(args->pid);
	task = get_pid_task(pid, PIDTYPE_PID);
	rcu_read_unlock();
	if (!task) {
		if (sched_nbia_debug)
			printk(KERN_INFO "[nbia_affinity_ctrl_work] %d task_struct not found!\n", args->pid);
		goto out;
	}
	if (task != &init_task) {
		unsigned long requested = (u32)args->mask;
		unsigned long actual = (u32)cpumask_bits(task->cpus_ptr)[0];
		unsigned int cpu;

		if (sched_nbia_debug) {
			printk(KERN_INFO "[nbia_affinity_ctrl_work] target_task:%d \n", args->pid);
			for_each_set_bit(cpu, &requested, 32)
				printk(KERN_INFO "[nbia_affinity_ctrl_work] args->new_mask:cpu:%d \n", cpu);
			for_each_set_bit(cpu, &actual, 32)
				printk(KERN_INFO "[nbia_affinity_ctrl_work] p->cpus_ptr cpu:%d!\n", cpu);
		}
		if (requested) {
			if (task->user_cpus_ptr)
				*cpumask_bits(task->user_cpus_ptr) = args->mask;
			ret = set_cpus_allowed_ptr(task, (const struct cpumask *)&args->mask);
			if (ret)
				printk(KERN_INFO "[nbia_affinity_ctrl_work] thread:%d cpus_allowed set failed。\n",
				       args->pid);
			if (sched_nbia_debug)
				printk(KERN_INFO "[nbia_affinity_ctrl_work] thread:%d cpus_allowed result, err:%d \n",
				       args->pid, ret);
		} else if (sched_nbia_debug) {
			printk(KERN_INFO "[nbia_affinity_ctrl_work] thread:%d change affinity not allowed\n", args->pid);
		}
	}
	put_task_struct(task);
out:
	mutex_unlock(&nbia_store_lock);
	kfree(args);
}

bool nbia_queue_work(struct kthread_work *work, bool *running)
{
	unsigned long flags;
	bool queued = false;

	raw_spin_lock_irqsave(&nbia_worker_lock, flags);
	*running = nbia_worker_running;
	if (*running)
		queued = kthread_queue_work(&nbia_worker, work);
	raw_spin_unlock_irqrestore(&nbia_worker_lock, flags);
	return queued;
}

noinline void q_affinity_work(pid_t pid, const s32 *mask)
{
	struct nbia_affinity_args *args;
	bool running, queued;

	if (pid < 1)
		return;
	if (!*mask) {
		printk(KERN_INFO "[nbia_q_affinity_work] ---- data err, mask is empty!\n");
		return;
	}
	args = kzalloc(sizeof(*args), GFP_ATOMIC);
	if (sched_nbia_debug)
		printk(KERN_INFO "[nbia_q_affinity_work] ---- target thread tid:%d\n", pid);
	if (!args) {
		if (sched_nbia_debug)
			printk(KERN_INFO "[nbia_q_affinity_work] ---- AffinityWork_Args kzalloc failed!\n");
		return;
	}
	args->pid = pid;
	args->mask = get_unaligned((const u64 *)mask);
	kthread_init_work(&args->work, nbia_affinity_ctrl_work);
	queued = nbia_queue_work(&args->work, &running);
	if (!running) {
		if (sched_nbia_debug)
			printk(KERN_INFO "[nbia_q_affinity_work] ---- kthread not started!\n");
		kfree(args);
	} else if (!queued) {
		if (sched_nbia_debug)
			printk(KERN_INFO "[nbia_q_affinity_work] ---- queuework failed!\n");
		kfree(args);
	}
}

bool change_allowed(bool allowed, const s32 *mask)
{
	return allowed && *mask != 0;
}

void change_affinity(pid_t pid, const u64 *mask, bool restore)
{
	struct nbia_task_state *state;
	struct task_struct *task;
	struct pid *target;
	int ret;

	if (pid < 1)
		return;
	if (!restore && !(u32)*mask) {
		printk(KERN_INFO "[nbia_change_affinity] thread:%d, inter func_change_affinity, restore:%d, mask is empty\n",
		       pid, 0);
		return;
	}
	rcu_read_lock();
	target = find_vpid(pid);
	task = get_pid_task(target, PIDTYPE_PID);
	rcu_read_unlock();
	if (!task) {
		printk(KERN_INFO "[nbia_change_affinity] thread:%d task_struct not found! \n", pid);
		return;
	}
	state = nbia_task_state(task);
	if (restore) {
		unsigned long bits = (u32)state->requested_mask;
		unsigned int cpu;

		state->pinned = 0;
		state->mask = -1;
		if (sched_nbia_debug)
			for_each_set_bit(cpu, &bits, 32)
				printk(KERN_INFO "[nbia_change_affinity] restore task-cpu:cpu:%d \n", cpu);
		ret = set_cpus_allowed_ptr(task, (const struct cpumask *)&state->requested_mask);
		if (ret) {
			printk(KERN_INFO "[nbia_change_affinity] thread:%d restore affinity set failed. \n", pid);
			q_affinity_work(pid, (const s32 *)&state->requested_mask);
		}
		printk(KERN_INFO "[nbia_change_affinity] thread:%d restore affinity err:%d \n", pid, ret);
	} else {
		state->pinned = 1;
		state->mask = current->pid;
		state->initial_mask = *mask;
		if ((u32)*mask) {
			if (task->user_cpus_ptr)
				*cpumask_bits(task->user_cpus_ptr) = *mask;
			ret = set_cpus_allowed_ptr(task, (const struct cpumask *)mask);
			if (ret) {
				printk(KERN_INFO "[nbia_change_affinity] thread:%d cpus_allowed set failed. \n", pid);
				q_affinity_work(pid, (const s32 *)mask);
			}
			printk(KERN_INFO "[nbia_change_affinity] thread:%d cpus_allowed result err::%d \n", pid, ret);
		} else {
			printk(KERN_INFO "[nbia_change_affinity] thread:%d change affinity not allowed!\n", pid);
			q_affinity_work(pid, (const s32 *)mask);
		}
	}
	put_task_struct(task);
}

static void nbia_affinity_debug(struct task_struct *task, bool early)
{
	if (!sched_nbia_debug)
		return;
	if (early) {
		printk(KERN_INFO "[nbia_sched_setaffinity_early]find target thread:%d, function caller:%d caller_comm:%s! \n",
		       task->pid, current->pid, current->comm);
		printk(KERN_INFO "[nbia_sched_setaffinity_early] thread:%d is on ctrl array! ignore thread:%d' setaffinity! \n",
		       task->pid, current->pid);
	} else {
		printk(KERN_INFO "[nbia_update_cpus_allowed]find target thread:%d, function caller:%d caller_comm:%s! \n",
		       task->pid, current->pid, current->comm);
		printk(KERN_INFO "[nbia_update_cpus_allowed] thread:%d is on ctrl array! ignore thread:%d' setaffinity! \n",
		       task->pid, current->pid);
	}
}

void nbia_sched_setaffinity_early(void *unused, struct task_struct *task,
				  const struct cpumask *mask, bool *handled)
{
	struct nbia_task_state *state = nbia_task_state(task);

	if (state->eligible != 1 || state->pinned != 1)
		return;
	*handled = true;
	nbia_affinity_debug(task, true);
	state->requested_mask = cpumask_bits(mask)[0];
	if ((u32)cpumask_bits(task->cpus_ptr)[0] != (u32)state->initial_mask) {
		if (sched_nbia_debug)
			printk(KERN_INFO "[nbia_sched_setaffinity_early] thread:%d' req cpumask not enable。change it! \n",
			       task->pid);
		q_affinity_work(task->pid, (const s32 *)&state->initial_mask);
	}
}

int nbia_update_cpus_allowed(void *unused, struct task_struct *task,
			     const struct cpumask *allowed,
			     const struct cpumask *requested, int *ret)
{
	struct nbia_task_state *state = nbia_task_state(task);

	if (state->eligible != 1 || state->pinned != 1 ||
	    ((u32)state->initial_mask & ~cpumask_bits(allowed)[0]))
		return 1;
	*ret = 0;
	nbia_affinity_debug(task, false);
	state->requested_mask = cpumask_bits(requested)[0];
	if ((u32)cpumask_bits(task->cpus_ptr)[0] != (u32)state->initial_mask) {
		if (sched_nbia_debug)
			printk(KERN_INFO "[nbia_update_cpus_allowed] thread:%d' req cpumask not enable。change it! \n",
			       task->pid);
		q_affinity_work(task->pid, (const s32 *)&state->initial_mask);
	}
	return 0;
}

/* Lifecycle entry points for the future complete NBIA initialization path. */
int nbia_start_worker(void)
{
	unsigned long flags;

	kthread_init_worker(&nbia_worker);
	nbia_thread = kthread_run(kthread_worker_fn, &nbia_worker, "kthread_nbia_walt");
	if (IS_ERR(nbia_thread)) {
		int error = PTR_ERR(nbia_thread);

		nbia_thread = NULL;
		return error;
	}
	raw_spin_lock_irqsave(&nbia_worker_lock, flags);
	nbia_worker_running = true;
	raw_spin_unlock_irqrestore(&nbia_worker_lock, flags);
	return 0;
}

void nbia_stop_worker(void)
{
	unsigned long flags;

	if (!nbia_thread)
		return;
	raw_spin_lock_irqsave(&nbia_worker_lock, flags);
	nbia_worker_running = false;
	raw_spin_unlock_irqrestore(&nbia_worker_lock, flags);
	kthread_flush_worker(&nbia_worker);
	kthread_stop(nbia_thread);
	nbia_thread = NULL;
}
