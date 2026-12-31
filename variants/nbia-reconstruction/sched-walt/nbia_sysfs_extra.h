/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_SYSFS_EXTRA_H
#define NX809J_NBIA_SYSFS_EXTRA_H

#include <linux/types.h>

struct kobject;
struct kobj_attribute;

/* Eight bytes per stock entry, including padding. */
struct nbia_cmask_bundle {
	s32 pid;
	u8 mask;
};
extern struct nbia_cmask_bundle cmask_bundles[100];
extern int bundles_array_index;

ssize_t sched_affinity_ctrl_show(struct kobject *, struct kobj_attribute *, char *);
ssize_t sched_affinity_ctrl_store(struct kobject *, struct kobj_attribute *, const char *, size_t);
int atoi(char *input);

#endif
