/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_SAFG_H
#define NX809J_NBIA_SAFG_H

unsigned int safg_adjust_util(unsigned int cpu, unsigned long *util);

struct rq;
void safg_sau_update_tick_handler(void *unused, struct rq *rq);

#endif
