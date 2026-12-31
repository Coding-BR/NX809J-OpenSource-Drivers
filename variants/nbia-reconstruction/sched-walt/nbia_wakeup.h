/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_WAKEUP_H
#define NX809J_NBIA_WAKEUP_H

struct task_struct;
void nbia_wakeup_new_task(void *unused, struct task_struct *task);

#endif
