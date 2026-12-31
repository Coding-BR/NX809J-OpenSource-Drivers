// SPDX-License-Identifier: GPL-2.0-only
#include <linux/cpu.h>
#include <linux/moduleparam.h>
#include <linux/percpu.h>
#include <linux/types.h>
#include "nbia_safg.h"
#include "nbia_trace.h"

static int safg_enable;
static int safg_policy = 4;
static int safg_reduce_pct = 90;
static int safg_reduce_maxutil_pct = 100;
module_param(safg_enable, int, 0644);
module_param(safg_policy, int, 0644);
module_param(safg_reduce_pct, int, 0644);
module_param(safg_reduce_maxutil_pct, int, 0644);

DEFINE_PER_CPU(unsigned long, sau_normal_util);
DEFINE_PER_CPU(unsigned long, sau_stall_util);

static u64 safg_positive_difference(u64 a, u64 b)
{
	u64 difference = a - b;

	return (s64)difference < 0 ? 0 : difference;
}

/*
 * The original traps for CPU indices outside its 32-CPU bound.
 * Leave the input unchanged for an invalid CPU.
 */
unsigned int safg_adjust_util(unsigned int cpu, unsigned long *util)
{
	u64 normal, stall, reduction, maximum, original;
	s32 policy;

	if (!READ_ONCE(safg_enable) || !util || cpu >= 32 || cpu >= nr_cpu_ids)
		return cpu;
	normal = min_t(u64, READ_ONCE(per_cpu(sau_normal_util, cpu)), 1024);
	stall = min_t(u64, READ_ONCE(per_cpu(sau_stall_util, cpu)), 1024);
	original = *util;
	reduction = stall * (s64)READ_ONCE(safg_reduce_pct) / 100;
	maximum = original * (s64)READ_ONCE(safg_reduce_maxutil_pct) / 100;
	policy = READ_ONCE(safg_policy);

	switch (policy) {
	case 1:
		*util = (s64)normal > (s64)original ? normal : original;
		break;
	case 3:
		*util = normal;
		break;
	case 4:
		*util = safg_positive_difference(original, min(reduction, maximum));
		break;
	case 5:
		*util = safg_positive_difference(normal, reduction);
		break;
	default:
		break;
	}
	trace_safg_sau_adjust_util(cpu, original, normal, stall,
				  (u64)(s64)READ_ONCE(safg_reduce_pct), original - min(reduction, maximum),
				  *util, policy);
	return cpu;
}
