/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_PRIORITY_H
#define NX809J_NBIA_PRIORITY_H

#include <linux/mutex.h>
#include <linux/types.h>

struct kobject;
struct kobj_attribute;

extern int sched_prio_adjusted_info[500];
extern u8 prio_adj_info_data_changed;
extern int ring_array_index;
extern struct mutex sysfs_store_lock;
ssize_t sched_prio_adjusted_info_show(struct kobject *, struct kobj_attribute *, char *);
ssize_t sched_prio_adjusted_info_store(struct kobject *, struct kobj_attribute *,
				      const char *, size_t);

#endif
