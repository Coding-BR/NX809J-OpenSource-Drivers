/* SPDX-License-Identifier: GPL-2.0-only */
#undef TRACE_SYSTEM
#define TRACE_SYSTEM schedwalt

#if !defined(_TRACE_NX809J_NBIA_H) || defined(TRACE_HEADER_MULTI_READ)
#define _TRACE_NX809J_NBIA_H

#include <linux/sched.h>
#include <linux/tracepoint.h>

TRACE_EVENT(safg_sau_adjust_util,
	TP_PROTO(int cpu, u64 orig, u64 normal, u64 stall, u64 reduce_pct,
		 u64 sau_result, u64 final_util, int policy),
	TP_ARGS(cpu, orig, normal, stall, reduce_pct, sau_result, final_util, policy),
	TP_STRUCT__entry(
		__field(int, cpu)
		__field(u64, orig)
		__field(u64, normal)
		__field(u64, stall)
		__field(u64, reduce_pct)
		__field(u64, sau_result)
		__field(u64, final_util)
		__field(int, policy)
	),
	TP_fast_assign(
		__entry->cpu = cpu;
		__entry->orig = orig;
		__entry->normal = normal;
		__entry->stall = stall;
		__entry->reduce_pct = reduce_pct;
		__entry->sau_result = sau_result;
		__entry->final_util = final_util;
		__entry->policy = policy;
	),
	TP_printk("cpu=%d orig=%llu normal=%llu stall=%llu reduce_pct=%llu sau_result=%llu final_util=%llu report_policy=%d",
		__entry->cpu, __entry->orig, __entry->normal, __entry->stall,
		__entry->reduce_pct, __entry->sau_result, __entry->final_util, __entry->policy)
);

TRACE_EVENT(safg_update_sau_counter,
	TP_PROTO(int cpu, u64 time, u64 delta_0, u64 delta_1, u64 delta_2,
		 u64 delta_3, u64 delta_time, u64 normal_util, u64 stall_util),
	TP_ARGS(cpu, time, delta_0, delta_1, delta_2, delta_3, delta_time, normal_util, stall_util),
	TP_STRUCT__entry(
		__field(int, cpu)
		__field(u64, time)
		__field(u64, delta_0)
		__field(u64, delta_1)
		__field(u64, delta_2)
		__field(u64, delta_3)
		__field(u64, delta_time)
		__field(u64, normal_util)
		__field(u64, stall_util)
	),
	TP_fast_assign(
		__entry->cpu = cpu;
		__entry->time = time;
		__entry->delta_0 = delta_0;
		__entry->delta_1 = delta_1;
		__entry->delta_2 = delta_2;
		__entry->delta_3 = delta_3;
		__entry->delta_time = delta_time;
		__entry->normal_util = normal_util;
		__entry->stall_util = stall_util;
	),
	TP_printk("cpu=%d delta_cntr=%llu,%llu,%llu,%llu delta_time=%llu util=%llu,%llu time=%llu",
		__entry->cpu, __entry->delta_0, __entry->delta_1, __entry->delta_2,
		__entry->delta_3, __entry->delta_time, __entry->normal_util,
		__entry->stall_util, __entry->time)
);

TRACE_EVENT(safg_sau_cnt_calc,
	TP_PROTO(int cpu, unsigned long avg_freq, unsigned long stall_avg,
		 unsigned long max_freq, unsigned long capacity),
	TP_ARGS(cpu, avg_freq, stall_avg, max_freq, capacity),
	TP_STRUCT__entry(
		__field(int, cpu)
		__field(unsigned long, avg_freq)
		__field(unsigned long, stall_avg)
		__field(unsigned long, max_freq)
		__field(unsigned long, capacity)
	),
	TP_fast_assign(
		__entry->cpu = cpu;
		__entry->avg_freq = avg_freq;
		__entry->stall_avg = stall_avg;
		__entry->max_freq = max_freq;
		__entry->capacity = capacity;
	),
	TP_printk("cpu=%d avg_freq=%lu stall_avg=%lu max_freq=%lu capacity=%lu",
		__entry->cpu, __entry->avg_freq, __entry->stall_avg,
		__entry->max_freq, __entry->capacity)
);

TRACE_EVENT(sched_nbia_task_demand_boost,
	TP_PROTO(struct task_struct *task, unsigned int pred_demand, unsigned int nbia_demand),
	TP_ARGS(task, pred_demand, nbia_demand),
	TP_STRUCT__entry(
		__array(char, comm, TASK_COMM_LEN)
		__field(pid_t, pid)
		__field(unsigned int, pred_demand)
		__field(unsigned int, nbia_demand)
	),
	TP_fast_assign(
		memcpy(__entry->comm, task->comm, TASK_COMM_LEN);
		__entry->pid = task->pid;
		__entry->pred_demand = pred_demand;
		__entry->nbia_demand = nbia_demand;
	),
	TP_printk("nbia_task_demand_boost %d (%s): pred_demand %u nbia_demand %d \n",
		__entry->pid, __entry->comm, __entry->pred_demand, __entry->nbia_demand)
);

TRACE_EVENT(sched_nbia_task_sched_switch,
	TP_PROTO(const char *p_comm, pid_t p_pid, unsigned long p_affinity,
		 const char *q_comm, pid_t q_pid, unsigned long q_affinity),
	TP_ARGS(p_comm, p_pid, p_affinity, q_comm, q_pid, q_affinity),
	TP_STRUCT__entry(
		__array(char, p_comm, TASK_COMM_LEN)
		__field(pid_t, p_pid)
		__field(unsigned long, p_affinity)
		__array(char, q_comm, TASK_COMM_LEN)
		__field(pid_t, q_pid)
		__field(unsigned long, q_affinity)
	),
	TP_fast_assign(
		memcpy(__entry->p_comm, p_comm, TASK_COMM_LEN);
		__entry->p_pid = p_pid;
		__entry->p_affinity = p_affinity;
		memcpy(__entry->q_comm, q_comm, TASK_COMM_LEN);
		__entry->q_pid = q_pid;
		__entry->q_affinity = q_affinity;
	),
	TP_printk("nbia_task_sched_switch pre %d (%s) affinity=%lx  next %d (%s) affinity=%lx \n",
		__entry->p_pid, __entry->p_comm, __entry->p_affinity,
		__entry->q_pid, __entry->q_comm, __entry->q_affinity)
);

#endif

#undef TRACE_INCLUDE_PATH
#define TRACE_INCLUDE_PATH ../../kernel/sched/walt
#undef TRACE_INCLUDE_FILE
#define TRACE_INCLUDE_FILE nbia_trace
#include <trace/define_trace.h>
