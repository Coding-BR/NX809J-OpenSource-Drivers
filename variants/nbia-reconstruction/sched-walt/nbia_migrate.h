/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_MIGRATE_H
#define NX809J_NBIA_MIGRATE_H

#include <linux/types.h>

struct kobject;
struct kobj_attribute;

extern u8 scp_udata[0x110];
extern int sched_early_up_migrate[8];
extern int sched_early_down_migrate[8];
unsigned int get_early_up_migrate(unsigned int cpu);
unsigned int get_early_down_migrate(unsigned int cpu);
ssize_t show_updown_migrate_handle(struct kobject *, struct kobj_attribute *, char *, bool);
ssize_t store_updown_migrate_handle(struct kobject *, struct kobj_attribute *, const char *, size_t, bool);
ssize_t sched_early_upmigrate_show(struct kobject *, struct kobj_attribute *, char *);
ssize_t sched_early_downmigrate_show(struct kobject *, struct kobj_attribute *, char *);
ssize_t sched_early_upmigrate_store(struct kobject *, struct kobj_attribute *, const char *, size_t);
ssize_t sched_early_downmigrate_store(struct kobject *, struct kobj_attribute *, const char *, size_t);

#endif
