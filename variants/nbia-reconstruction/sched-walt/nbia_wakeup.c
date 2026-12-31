// SPDX-License-Identifier: GPL-2.0-only
#include <linux/bitops.h>
#include <linux/compiler.h>
#include <linux/printk.h>
#include <linux/sched.h>
#include <linux/slab.h>
#include "nbia_boost.h"
#include "nbia_priority.h"
#include "nbia_restore.h"
#include "nbia_scp_controls.h"
#include "nbia_task.h"
#include "nbia_wakeup.h"

#define NBIA_WAKEUP_ENTRIES 100
#define NBIA_WAKEUP_FIELDS 5

static bool nbia_restore_policy(unsigned int policy)
{
	return policy == 1 || policy == 2;
}

void nbia_wakeup_new_task(void *unused, struct task_struct *task)
{
	struct nbia_task_state *creator = nbia_task_state(current);
	unsigned int policy, i;
	int *entry;
	u64 *mask;

	/* The stock path dereferences a null task after checking the flag. */
	if (!task)
		return;
	policy = READ_ONCE(task->policy);
	if (READ_ONCE(creator->eligible) == 1 && READ_ONCE(creator->queued) == 1 &&
	    nbia_restore_policy(policy) && nbia_restore_policy(READ_ONCE(current->policy))) {
		q_restore_cfs_task(task->pid, READ_ONCE(creator->static_prio));
		if (READ_ONCE(scp_udata[0x108]) == 1)
			printk(KERN_INFO "[check_scpt_child_state]----creator_pid:%d child task:%d, child comm:%s\n",
			       current->pid, task->pid, task->comm);
	}
	if (READ_ONCE(prio_adj_info_data_changed) != 1 ||
	    (policy <= 7 && ((1U << policy) & 0x89)) ||
	    READ_ONCE(nbia_task_state(task)->eligible) != 1)
		return;

	/* The wakeup path may run in atomic context. Writers use a mutex. */
	for (i = 0; i < NBIA_WAKEUP_ENTRIES; i++) {
		entry = &sched_prio_adjusted_info[i * NBIA_WAKEUP_FIELDS];
		if (READ_ONCE(sched_nbia_debug))
			printk(KERN_INFO "[nbia_wake_up_new_task]----orig-pid:%d new-task-pid:%d new-task-parent-tid:%d \n",
			       READ_ONCE(entry[0]), task->tgid, current->pid);
		if (READ_ONCE(entry[0]) == task->tgid && READ_ONCE(entry[1]) == current->pid)
			goto found;
	}
	return;

found:
	q_restore_cfs_task(task->pid, READ_ONCE(entry[3]));
	{
		int requested = READ_ONCE(entry[4]);

		mask = kzalloc(sizeof(*mask), GFP_ATOMIC);
		if (!mask)
			return;
		for (i = 0; i < 8; i++) {
			int bit = 1U << i;
			int result = bit & requested;

			if (READ_ONCE(sched_nbia_debug))
				printk(KERN_INFO "[nbia_wake_up_new_task]----orig-allow_cpu:%d cpu_bit_desc:%d result:%d \n",
				       requested, bit, result);
			if (result)
				WRITE_ONCE(*mask, READ_ONCE(*mask) | BIT_ULL(i));
		}
		kfree(mask);
	}
	if (READ_ONCE(sched_nbia_debug))
		printk(KERN_INFO "[nbia_wake_up_new_task] exec finish!\n");
}
