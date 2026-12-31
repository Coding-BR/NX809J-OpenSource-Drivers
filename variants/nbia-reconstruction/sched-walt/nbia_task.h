/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_TASK_H
#define NX809J_NBIA_TASK_H

#include <linux/types.h>

struct task_struct;

/* Stock task-local fields begin at offset 448 in dynamic vendor data. */
#define NBIA_TASK_OFFSET 448
struct nbia_task_state {
	u64 reserved;
	u8 eligible;
	u8 pinned;
	u16 padding;
	s32 mask;
	u64 initial_mask;
	u64 requested_mask;
	s32 queued;
	s32 static_prio;
	u64 work;
};

struct nbia_task_state *nbia_task_state(struct task_struct *task);
struct task_struct *nbia_fork_init(struct task_struct *task);

#endif
