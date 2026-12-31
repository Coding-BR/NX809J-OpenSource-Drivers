// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kobject.h>
#include <linux/printk.h>
#include <linux/string.h>
#include <linux/sysfs.h>
#include <linux/unaligned.h>
#include <trace/hooks/sched.h>
#include "nbia_affinity.h"
#include "nbia_boost.h"
#include "nbia_controls.h"
#include "nbia_init.h"
#include "nbia_migrate.h"
#include "nbia_priority.h"
#include "nbia_ring.h"
#include "nbia_safg.h"
#include "nbia_scp_controls.h"
#include "nbia_sysfs_extra.h"

/* Recovered stock attribute order and permissions. */
#define NBIA_ATTR(name) \
	static struct kobj_attribute name##_attr = \
		__ATTR(name, 0664, name##_show, name##_store)

NBIA_ATTR(sched_nbia_rate_tns);
NBIA_ATTR(sched_nbia_rbuffer_size);
NBIA_ATTR(sched_nbia_queuework_enable);
NBIA_ATTR(sched_prio_adjusted_info);
NBIA_ATTR(sched_affinity_ctrl);
NBIA_ATTR(sched_nbia_debug);
NBIA_ATTR(sched_class_persisted);
NBIA_ATTR(sched_class_persisted_active_tms);
NBIA_ATTR(sched_class_persisted_debug);
NBIA_ATTR(sched_early_upmigrate);
NBIA_ATTR(sched_early_downmigrate);
#undef NBIA_ATTR

static struct attribute *nbia_attrs[] = {
	&sched_nbia_rate_tns_attr.attr,
	&sched_nbia_rbuffer_size_attr.attr,
	&sched_nbia_queuework_enable_attr.attr,
	&sched_prio_adjusted_info_attr.attr,
	&sched_affinity_ctrl_attr.attr,
	&sched_nbia_debug_attr.attr,
	&sched_class_persisted_attr.attr,
	&sched_class_persisted_active_tms_attr.attr,
	&sched_class_persisted_debug_attr.attr,
	&sched_early_upmigrate_attr.attr,
	&sched_early_downmigrate_attr.attr,
	NULL,
};

static const struct attribute_group nbia_attr_group = {
	.attrs = nbia_attrs,
};

u64 sched_nbia_render_tid_array;
static struct kobject *nbia_kobj;

/*
 * Called once from walt_init. Publish sysfs only after the worker and hook
 * are ready. A failed step releases resources acquired by this attempt.
 */
int nbia_init(void)
{
	bool created_ring = false;
	int ret;

	sched_nbia_render_tid_array = 0;
	memset(sched_early_up_migrate, 0, sizeof(sched_early_up_migrate));
	memset(sched_early_down_migrate, 0, sizeof(sched_early_down_migrate));
	memset(sched_prio_adjusted_info, 0, sizeof(sched_prio_adjusted_info));
	memset(cmask_bundles, 0, sizeof(cmask_bundles));
	memset(scp_udata, 0, sizeof(scp_udata));
	put_unaligned(32000000ULL, (u64 *)(scp_udata + 0xf8));
	bundles_array_index = 0;
	ring_array_index = 0;
	sched_nbia_debug = 0;
	sched_nbia_class_persisted_debug = 0;
	sched_nbia_queuework_enable = 1;
	sched_nbia_rate_tns = 0;

	mutex_lock(&r_buffer_lock);
	if (!r_buffer) {
		r_buffer = createRingBuffer(10000);
		created_ring = !!r_buffer;
	}
	mutex_unlock(&r_buffer_lock);
	if (!r_buffer)
		return -ENOMEM;

	nbia_kobj = kobject_create_and_add("nbia", NULL);
	if (!nbia_kobj) {
		ret = -ENOMEM;
		goto free_ring;
	}
	ret = nbia_start_worker();
	if (ret)
		goto put_kobj;
	ret = register_trace_android_vh_sched_setaffinity_early(
			nbia_sched_setaffinity_early, NULL);
	if (ret)
		goto stop_worker;
	ret = register_trace_android_vh_scheduler_tick(
			safg_sau_update_tick_handler, NULL);
	if (ret)
		goto unregister_affinity;
	ret = sysfs_create_group(nbia_kobj, &nbia_attr_group);
	if (ret)
		goto unregister_tick;
	return 0;

unregister_tick:
	unregister_trace_android_vh_scheduler_tick(
			safg_sau_update_tick_handler, NULL);
unregister_affinity:
	unregister_trace_android_vh_sched_setaffinity_early(
			nbia_sched_setaffinity_early, NULL);
	tracepoint_synchronize_unregister();
stop_worker:
	nbia_stop_worker();
put_kobj:
	kobject_put(nbia_kobj);
	nbia_kobj = NULL;
free_ring:
	if (created_ring) {
		mutex_lock(&r_buffer_lock);
		destroyRingBuffer(r_buffer);
		r_buffer = NULL;
		mutex_unlock(&r_buffer_lock);
	}
	return ret;
}
