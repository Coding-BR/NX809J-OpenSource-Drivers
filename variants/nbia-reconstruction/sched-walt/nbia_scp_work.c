// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kthread.h>
#include <linux/pid.h>
#include <linux/printk.h>
#include <linux/rcupdate.h>
#include <linux/sched.h>
#include <linux/sched/clock.h>
#include <linux/sched/task.h>
#include <linux/sched/types.h>
#include <linux/slab.h>
#include <linux/string.h>
#include <linux/unaligned.h>
#include "nbia_affinity.h"
#include "nbia_scp_controls.h"
#include "nbia_scp_work.h"
#include "nbia_task.h"
#include "walt.h"

struct nbia_scp_args {
	pid_t pid;
	struct kthread_work work;
};

static_assert(offsetof(struct nbia_scp_args, work) == 8);
static_assert(sizeof(struct nbia_scp_args) == 48);

static u64 scp_read_u64(unsigned int offset)
{
	return get_unaligned((u64 *)(scp_udata + offset));
}

static int scp_read_s32(unsigned int offset)
{
	return (s32)get_unaligned((u32 *)(scp_udata + offset));
}

static bool scp_rt_policy(unsigned int policy)
{
	return policy == 1 || policy == 2;
}

static bool scp_name_matches(struct task_struct *task, const char *name)
{
	size_t task_len = strnlen(task->comm, TASK_COMM_LEN);
	size_t name_len = strnlen(name, TASK_COMM_LEN);

	return task_len == name_len && !memcmp(task->comm, name, task_len);
}

void scp_work(struct kthread_work *work)
{
	struct nbia_scp_args *args;
	struct nbia_task_state *state;
	struct task_struct *task;
	struct pid *pid;
	u64 now = sched_clock(), start, active;
	int mode, count, i;

	if ((unsigned long)work == offsetof(struct nbia_scp_args, work)) {
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[scp_work] scp_kwork_data is null!\n");
		return;
	}
	if (!work)
		return;
	args = container_of(work, struct nbia_scp_args, work);
	mutex_lock(&scp_data_lock);
	rcu_read_lock();
	pid = find_vpid(args->pid);
	task = get_pid_task(pid, PIDTYPE_PID);
	rcu_read_unlock();
	if (!task) {
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[scp_work] %d task_struct not found!\n", args->pid);
		goto out;
	}
	state = nbia_task_state(task);
	mode = scp_read_s32(0);
	start = scp_read_u64(0x100);
	active = scp_read_u64(0xf8);
	if (READ_ONCE(scp_udata[0x108]))
		printk(KERN_INFO "[scp_work] target_task:%d game_pid:%d task-tgid:%d task-token:%llu scp_udata_token:%llu \n",
		       args->pid, mode, task->tgid, state->work, start);
	if (mode && mode == task->tgid && (!start || start != state->work)) {
		if (state->queued == 1)
			state->queued = 3;
		else if (state->queued == 2)
			state->queued = 0;
	}
	if (!mode || mode != task->tgid) {
		if ((state->queued | 2) == 3) {
			state->queued = 3;
			goto restore;
		}
		if (state->queued != 0)
			goto release;
	}
	switch (state->queued) {
	case 0:
		if (READ_ONCE(scp_udata[0x108]) & 1)
			printk(KERN_INFO "[scp_work]----uspspace add p-thread:%s!\n", task->comm);
		count = clamp(scp_read_s32(4), 0, 10);
		for (i = 0; i < count; i++) {
			char name[TASK_COMM_LEN + 1];

			memcpy(name, scp_udata + 8 + i * 24, TASK_COMM_LEN);
			name[TASK_COMM_LEN] = '\0';

			bool match = scp_name_matches(task, name);
			size_t task_len = strnlen(task->comm, TASK_COMM_LEN);
			size_t name_len = strnlen(name, TASK_COMM_LEN);

			if (READ_ONCE(scp_udata[0x108]) == 1 && task_len >= name_len) {
				printk(KERN_INFO "[scp_work]----scp_udata:index:%d thread:%s!\n", i, name);
				printk(KERN_INFO "[scp_work]----uspspace add p-thread:%s! is_scpt:%d\n",
				       task->comm, match);
			}
			if (match) {
				state->queued = 1;
				state->work = start;
				if (READ_ONCE(scp_udata[0x108]) == 1)
					printk(KERN_INFO "[scp_work]----scp_udata thread-%d is scpt!\n", args->pid);
				break;
			}
			state->queued = 2;
			state->work = start;
		}
		if (state->queued == 2)
			break;
		fallthrough;
	case 1:
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[scp_work]%d thread %s last_arrival:%llu now-scp_udata.active_tms:%llu p.sum_exec_runtime:%llu!\n",
			       task->pid, task->comm, task->sched_info.last_arrival,
			       now - active, task->se.sum_exec_runtime);
		if (READ_ONCE(task->sched_info.last_arrival) <= now - active ||
		    READ_ONCE(task->se.sum_exec_runtime) <= active) {
			if (READ_ONCE(scp_udata[0x108]) == 1)
				printk(KERN_INFO "[scp_work]%d thread %s exec time not fit!\n", task->pid, task->comm);
			state->queued = 2;
			state->work = start;
			break;
		}
		if (state->queued != 1 || scp_rt_policy(task->policy))
			break;
		state->static_prio = task->static_prio;
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[scp_work]%d thread %s not rt sched class!\n", task->pid, task->comm);
		count = clamp(scp_read_s32(4), 0, 10);
		for (i = 0; i < count; i++) {
			unsigned int base = 8 + i * 24;
			char name[TASK_COMM_LEN + 1];
			struct sched_param param = { .sched_priority = scp_read_s32(base + 20) };
			int policy = scp_read_s32(base + 16);
			int ret;

			memcpy(name, scp_udata + base, TASK_COMM_LEN);
			name[TASK_COMM_LEN] = '\0';
			if (!scp_name_matches(task, name)) {
				if (READ_ONCE(scp_udata[0x108]) == 1)
					printk(KERN_INFO "[scp_work]%d thread %s not found in index:%d-(comm:%s)of scp_udata!\n",
					       task->pid, task->comm, i, name);
				continue;
			}
			ret = sched_setscheduler_nocheck(task, policy, &param);
			if (ret) {
				/* A rejected scheduling request must not panic the kernel. */
				printk(KERN_INFO "[scp_work]%d thread %s set rt sched class failed!\n",
				       task->pid, task->comm);
				break;
			}
			if (!scp_rt_policy(task->policy))
				printk(KERN_INFO "[scp_work]%d thread %s set rt sched class failed!\n",
				       task->pid, task->comm);
			else if (READ_ONCE(scp_udata[0x108]) == 1)
				printk(KERN_INFO "[scp_work]%d thread %s set rt sched class success!\n",
				       task->pid, task->comm);
		}
		break;
	case 3:
restore:
		if (state->queued == 3 && task->static_prio >= 100 && task->normal_prio >= 100) {
			if (scp_rt_policy(task->policy))
				printk(KERN_INFO "[scp_work]--restore cfs sched_class--task:%d, %s\n",
				       task->pid, task->comm);
			state->queued = 0;
			state->work = 0;
		}
		break;
	default:
		break;
	}
release:
	put_task_struct(task);
out:
	mutex_unlock(&scp_data_lock);
	kfree(args);
}

noinline void q_scp_work(struct task_struct *creator, struct task_struct *task)
{
	struct nbia_task_state *state;
	struct nbia_scp_args *args;
	bool running, queued;
	int mode;
	u64 start;

	if (!creator || !task || READ_ONCE(nbia_task_state(creator)->eligible) != 1 ||
	    READ_ONCE(nbia_task_state(task)->eligible) != 1 || creator->tgid != task->tgid)
		return;
	state = nbia_task_state(task);
	mode = scp_read_s32(0);
	start = scp_read_u64(0x100);
	if (mode && mode == task->tgid) {
		if (start && start == READ_ONCE(state->work) &&
		    (READ_ONCE(state->queued) == 2 ||
		     (READ_ONCE(state->queued) == 1 && scp_rt_policy(task->policy))))
			return;
	} else if ((READ_ONCE(state->queued) | 2) != 3) {
		return;
	}
	args = kzalloc(sizeof(*args), GFP_ATOMIC);
	if (!args) {
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[q_scp_work]----scp_kwork_data kzalloc failed! task:%s\n", task->comm);
		return;
	}
	args->pid = task->pid;
	kthread_init_work(&args->work, scp_work);
	queued = nbia_queue_work(&args->work, &running);
	if (!queued) {
		if (running && READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[q_scp_work]----queue work failed! task:%s\n", task->comm);
		kfree(args);
		return;
	}
	if (READ_ONCE(scp_udata[0x108]) == 1)
		printk(KERN_INFO "[q_scp_work]----queue work success! task:%s\n", task->comm);
}

void nbia_android_rvh_wakeup_success(struct task_struct *creator, struct task_struct *task)
{
	if (!READ_ONCE(walt_disabled))
		q_scp_work(creator, task);
}
