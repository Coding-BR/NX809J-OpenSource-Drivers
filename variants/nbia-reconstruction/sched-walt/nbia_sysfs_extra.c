// SPDX-License-Identifier: GPL-2.0-only
#include <linux/build_bug.h>
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/printk.h>
#include <linux/string.h>
#include "nbia_affinity.h"
#include "nbia_controls.h"
#include "nbia_priority.h"
#include "nbia_sysfs_extra.h"

struct nbia_cmask_bundle cmask_bundles[100];
int bundles_array_index;

static_assert(sizeof(struct nbia_cmask_bundle) == 8);
static_assert(offsetof(struct nbia_cmask_bundle, mask) == 4);

int atoi(char *input)
{
	if (!input)
		return 0;
	return (s32)nbia_parse_decimal(strim(input));
}

ssize_t sched_affinity_ctrl_show(struct kobject *kobj, struct kobj_attribute *attr,
				char *buf)
{
	char output[256];

	mutex_lock(&sysfs_store_lock);
	snprintf(output, sizeof(output), "[%d, %d] [%d, %d] [%d, %d] [%d, %d]\n",
		 cmask_bundles[0].pid, cmask_bundles[0].mask,
		 cmask_bundles[1].pid, cmask_bundles[1].mask,
		 cmask_bundles[2].pid, cmask_bundles[2].mask,
		 cmask_bundles[3].pid, cmask_bundles[3].mask);
	mutex_unlock(&sysfs_store_lock);
	return snprintf(buf, 256, "%s\n", output);
}

ssize_t sched_affinity_ctrl_store(struct kobject *kobj, struct kobj_attribute *attr,
				 const char *buf, size_t count)
{
	char input[256], *cursor, *token;
	int values[2] = { -1, 0 };
	unsigned int n = 0, i;
	bool inserted;
	u64 mask;

	strncpy(input, buf, 255);
	input[255] = '\0';
	printk(KERN_INFO "sched_affinity_ctrl_store-buf:%s \n", buf);
	if (!strchr(input, '@'))
		return count;
	cursor = input;
	while (cursor) {
		token = strsep(&cursor, "@");
		if (!token || !*token)
			continue;
		if (n >= ARRAY_SIZE(values))
			return count;
		values[n++] = atoi(token);
	}
	if (values[0] == 0 && values[1] >= 0) {
		mutex_lock(&sysfs_store_lock);
		for (i = 0; i < ARRAY_SIZE(cmask_bundles); i++) {
			if (values[1] ? cmask_bundles[i].pid != values[1] :
			    cmask_bundles[i].pid <= 0)
				continue;
			mask = 0;
			change_affinity(cmask_bundles[i].pid, &mask, true);
			cmask_bundles[i].pid = 0;
			cmask_bundles[i].mask = 0;
		}
		mutex_unlock(&sysfs_store_lock);
		return count;
	}
	if (values[0] < 1 || values[1] < 1)
		return count;
	if (values[1] > 255) {
		printk(KERN_INFO "sched_affinity_ctrl_store:affinity value invalid! max-value:255 \n");
		return -EINVAL;
	}

	mutex_lock(&sysfs_store_lock);
	for (i = 0; i < ARRAY_SIZE(cmask_bundles); i++)
		if (cmask_bundles[i].pid == values[0])
			break;
	inserted = i == ARRAY_SIZE(cmask_bundles);
	if (!inserted) {
		printk(KERN_INFO "sched_affinity_ctrl_store-buf:%d in the array! \n", values[0]);
	} else {
		printk(KERN_INFO "sched_affinity_ctrl_store-buf:%d not in the array! \n", values[0]);
		/* Bound the index even after the signed counter wraps. */
		i = (u32)bundles_array_index % ARRAY_SIZE(cmask_bundles);
		bundles_array_index = (u32)bundles_array_index + 1;
		if (cmask_bundles[i].pid > 0) {
			mask = 0;
			change_affinity(cmask_bundles[i].pid, &mask, true);
			cmask_bundles[i].pid = 0;
			cmask_bundles[i].mask = 0;
		}
	}
	mask = (u8)values[1];
	change_affinity(values[0], &mask, false);
	cmask_bundles[i].pid = values[0];
	cmask_bundles[i].mask = values[1];
	mutex_unlock(&sysfs_store_lock);
	if (inserted)
		printk(KERN_INFO "sched_affinity_ctrl_store-buf:%d add item finish! \n", values[0]);
	return count;
}
