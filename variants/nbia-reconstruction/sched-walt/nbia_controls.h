/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_CONTROLS_H
#define NX809J_NBIA_CONTROLS_H

#include <linux/mutex.h>
#include <linux/types.h>

struct kobject;
struct kobj_attribute;
struct nbia_ring;

extern struct nbia_ring *r_buffer;
extern struct mutex r_buffer_lock;
extern int sched_nbia_queuework_enable;
extern int sched_nbia_rate_tns;
u32 nbia_parse_decimal(const char *input);

#define NBIA_CONTROL_DECL(name) \
	ssize_t name##_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf); \
	ssize_t name##_store(struct kobject *kobj, struct kobj_attribute *attr, \
			    const char *buf, size_t count)

NBIA_CONTROL_DECL(sched_nbia_debug);
NBIA_CONTROL_DECL(sched_nbia_queuework_enable);
NBIA_CONTROL_DECL(sched_nbia_rate_tns);
NBIA_CONTROL_DECL(sched_nbia_rbuffer_size);
#undef NBIA_CONTROL_DECL

#endif
