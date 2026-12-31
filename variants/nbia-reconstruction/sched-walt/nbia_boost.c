// SPDX-License-Identifier: GPL-2.0-only
#include <linux/printk.h>
#include <linux/sched.h>
#include "nbia_boost.h"
#include "walt.h"

/* The stock module initializes these controls to zero. */
int sched_nbia_debug;
int sysctl_sched_nbia_dp;
unsigned int sysctl_sched_nbia_dp_array[12];

unsigned int nbia_task_demand_boost(struct task_struct *task, unsigned int demand)
{
	unsigned int offset, pid, threshold, shift;

	if (walt_disabled || !sysctl_sched_nbia_dp)
		return demand;
	if (sched_nbia_debug)
		printk(KERN_INFO "nbia_task_demand_boost sysctl_sched_nbia_dp:%d \n",
		       sysctl_sched_nbia_dp);

	pid = task->pid;
	for (offset = 0; offset < 12; offset += 3)
		if (sysctl_sched_nbia_dp_array[offset] &&
		    sysctl_sched_nbia_dp_array[offset] == pid)
			break;
	if (offset == 12)
		return demand;

	threshold = sysctl_sched_nbia_dp_array[offset + 1];
	if (!threshold || threshold > demand)
		return demand;
	shift = sysctl_sched_nbia_dp_array[offset + 2];
	if (shift >= 1 && shift <= 6)
		demand += demand >> shift;
	return demand;
}
