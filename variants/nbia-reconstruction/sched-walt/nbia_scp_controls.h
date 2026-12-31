/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_SCP_CONTROLS_H
#define NX809J_NBIA_SCP_CONTROLS_H

#include <linux/mutex.h>
#include <linux/types.h>

struct kobject;
struct kobj_attribute;

/* Stock SCP storage, with only the identified fields currently in use. */
extern u8 scp_udata[0x110];
extern struct mutex scp_data_lock;
extern int sched_nbia_class_persisted_debug;

#define NBIA_SCP_CONTROL(name) \
	ssize_t name##_show(struct kobject *, struct kobj_attribute *, char *); \
	ssize_t name##_store(struct kobject *, struct kobj_attribute *, const char *, size_t)

NBIA_SCP_CONTROL(sched_class_persisted);
NBIA_SCP_CONTROL(sched_class_persisted_debug);
NBIA_SCP_CONTROL(sched_class_persisted_active_tms);
#undef NBIA_SCP_CONTROL

#endif
