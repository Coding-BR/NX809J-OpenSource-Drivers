// SPDX-License-Identifier: GPL-2.0-only
#include <linux/arch_topology.h>
#include <linux/cpu.h>
#include <linux/ktime.h>
#include <asm/sysreg.h>
#include <linux/moduleparam.h>
#include <linux/percpu.h>
#include <linux/types.h>
#include "nbia_safg.h"
#include "nbia_trace.h"
#include "walt.h"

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
DEFINE_PER_CPU(u64[4], sau_cntr);
DEFINE_PER_CPU(u64[4], sau_prev_cntr);
DEFINE_PER_CPU(u64[4], sau_delta);
DEFINE_PER_CPU(u64, sau_update_delta_time);
DEFINE_PER_CPU(u64, sau_last_update_time);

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

/*
 * This callback must run on the CPU whose counters are read. Registration
 * remains pending until the target's AMU access and lifecycle are verified.
 */
void safg_sau_update_tick_handler(void *unused, struct rq *rq)
{
	struct walt_sched_cluster *cluster;
	struct walt_rq *wrq;
	unsigned long capacity, scale;
	u64 now = ktime_get(), elapsed, avg, stall, counters[4];
	u32 divisor, freq;
	int cpu, i;

	if (!READ_ONCE(safg_enable))
		return;
	cpu = raw_smp_processor_id();
	if (cpu < 0 || cpu >= 32 || cpu >= nr_cpu_ids)
		return;
#ifdef CONFIG_ARM64_AMU_EXTN
	if (((read_sysreg(id_aa64pfr0_el1) & ID_AA64PFR0_EL1_AMU_MASK) >>
	     ID_AA64PFR0_EL1_AMU_SHIFT) < ID_AA64PFR0_EL1_AMU_IMP)
		return;
#else
	return;
#endif
	if (now - per_cpu(sau_last_update_time, cpu) <= 8000000ULL)
		return;

#ifdef CONFIG_ARM64_AMU_EXTN
	counters[0] = read_sysreg_s(SYS_AMEVCNTR0_EL0(1));
	counters[1] = read_sysreg_s(SYS_AMEVCNTR0_EL0(0));
	counters[2] = read_sysreg_s(SYS_AMEVCNTR0_EL0(2));
	counters[3] = read_sysreg_s(SYS_AMEVCNTR0_EL0(3));
#else
	return;
#endif
	for (i = 0; i < 4; i++) {
		per_cpu(sau_cntr, cpu)[i] = counters[i];
		per_cpu(sau_delta, cpu)[i] = counters[i] - per_cpu(sau_prev_cntr, cpu)[i];
		per_cpu(sau_prev_cntr, cpu)[i] = counters[i];
	}
	elapsed = now - per_cpu(sau_last_update_time, cpu);
	per_cpu(sau_update_delta_time, cpu) = elapsed;
	per_cpu(sau_last_update_time, cpu) = now;
	trace_safg_update_sau_counter(cpu, now, per_cpu(sau_delta, cpu)[0],
		per_cpu(sau_delta, cpu)[1], per_cpu(sau_delta, cpu)[2],
		per_cpu(sau_delta, cpu)[3], elapsed, per_cpu(sau_normal_util, cpu),
		per_cpu(sau_stall_util, cpu));

	if (!elapsed)
		goto clear;
	avg = per_cpu(sau_delta, cpu)[1] ?
		1000000ULL * per_cpu(sau_delta, cpu)[1] / elapsed : 2000;
	stall = 1000000ULL * per_cpu(sau_delta, cpu)[3] / elapsed;
	wrq = &per_cpu(walt_rq, cpu);
	cluster = READ_ONCE(wrq->cluster);
	capacity = READ_ONCE(wrq->cpu_capacity_orig);
	scale = READ_ONCE(per_cpu(cpu_scale, cpu));
	if (!cluster)
		goto clear;
	freq = READ_ONCE(cluster->max_possible_freq);
	/* ARM64 division by zero produces zero in the stock calculation. */
	divisor = scale ? (u32)((freq % scale) * capacity / scale) +
			  (u32)(freq / scale) * (u32)capacity : 0;
	if (divisor) {
		per_cpu(sau_normal_util, cpu) = capacity * avg / divisor;
		per_cpu(sau_stall_util, cpu) = capacity * stall / divisor;
	} else {
		per_cpu(sau_normal_util, cpu) = 0;
		per_cpu(sau_stall_util, cpu) = 0;
	}
	/* The stock trace passes the computed divisor as max_freq. */
	trace_safg_sau_cnt_calc(cpu, avg, stall, divisor, capacity);
	return;
clear:
	per_cpu(sau_normal_util, cpu) = 0;
	per_cpu(sau_stall_util, cpu) = 0;
}
