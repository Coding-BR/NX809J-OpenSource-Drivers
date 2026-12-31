/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_BOOST_H
#define NX809J_NBIA_BOOST_H

struct task_struct;
extern int sched_nbia_debug;
extern int sysctl_sched_nbia_dp;
extern unsigned int sysctl_sched_nbia_dp_array[12];
unsigned int nbia_task_demand_boost(struct task_struct *task, unsigned int demand);

#endif
