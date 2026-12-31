// SPDX-License-Identifier: GPL-2.0-only
#include <linux/build_bug.h>
#include <linux/cred.h>
#include <linux/sched/task.h>
#include <linux/stddef.h>
#include "nbia_task.h"
#include "walt.h"

static_assert(sizeof(struct walt_task_struct) == NBIA_TASK_OFFSET);
static_assert(sizeof(struct nbia_task_state) == 48);
static_assert(NBIA_TASK_OFFSET + sizeof(struct nbia_task_state) <=
	      CONFIG_GKI_TASK_STRUCT_VENDOR_SIZE_MAX);
static_assert(offsetof(struct nbia_task_state, eligible) == 8);
static_assert(offsetof(struct nbia_task_state, pinned) == 9);
static_assert(offsetof(struct nbia_task_state, mask) == 12);
static_assert(offsetof(struct nbia_task_state, initial_mask) == 16);
static_assert(offsetof(struct nbia_task_state, requested_mask) == 24);
static_assert(offsetof(struct nbia_task_state, queued) == 32);
static_assert(offsetof(struct nbia_task_state, static_prio) == 36);
static_assert(offsetof(struct nbia_task_state, work) == 40);

struct nbia_task_state *nbia_task_state(struct task_struct *task)
{
	return (void *)((char *)android_task_vendor_data(task) + NBIA_TASK_OFFSET);
}

struct task_struct *nbia_fork_init(struct task_struct *task)
{
	struct nbia_task_state *state = nbia_task_state(task);
	const struct cred *cred = rcu_access_pointer(task->real_cred);
	u64 mask = cpumask_bits(&task->cpus_mask)[0];

	if (cred)
		state->eligible = (__kuid_val(cred->uid) >> 4) > 0x270;
	state->pinned = 0;
	state->mask = -1;
	state->initial_mask = mask;
	state->requested_mask = mask;
	state->queued = 0;
	state->static_prio = task->static_prio;
	state->work = 0;
	return task;
}
