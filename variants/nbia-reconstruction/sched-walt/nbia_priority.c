// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/printk.h>
#include <linux/string.h>
#include "nbia_controls.h"
#include "nbia_priority.h"

#define NBIA_PRIORITY_ENTRIES 100
#define NBIA_PRIORITY_FIELDS 5

int sched_prio_adjusted_info[NBIA_PRIORITY_ENTRIES * NBIA_PRIORITY_FIELDS];
u8 prio_adj_info_data_changed;
int ring_array_index;
DEFINE_MUTEX(sysfs_store_lock);

ssize_t sched_prio_adjusted_info_show(struct kobject *kobj, struct kobj_attribute *attr,
				      char *buf)
{
	char output[256];
	int v[20];

	mutex_lock(&sysfs_store_lock);
	memcpy(v, sched_prio_adjusted_info, sizeof(v));
	mutex_unlock(&sysfs_store_lock);
	snprintf(output, sizeof(output),
		 "[%d, %d, %d, %d, %d] [%d, %d, %d, %d, %d] "
		 "[%d, %d, %d, %d, %d] [%d, %d, %d, %d, %d]\n",
		 v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9],
		 v[10], v[11], v[12], v[13], v[14], v[15], v[16], v[17], v[18], v[19]);
	return snprintf(buf, 256, "%s\n", output);
}

ssize_t sched_prio_adjusted_info_store(struct kobject *kobj, struct kobj_attribute *attr,
				       const char *buf, size_t count)
{
	char input[256], *cursor, *token;
	int values[NBIA_PRIORITY_FIELDS] = { -1, 0, 0, 0, 0 };
	unsigned int n = 0, i;
	int *entry;

	strncpy(input, buf, 255);
	input[255] = '\0';
	printk(KERN_INFO "sched_prio_adjusted_info_store-buf:%s \n", input);
	if (!strchr(input, '@'))
		return count;
	cursor = input;
	while (cursor && n < NBIA_PRIORITY_FIELDS) {
		token = strsep(&cursor, "@");
		if (token && *token)
			values[n++] = (s32)nbia_parse_decimal(token);
	}
	if (n < 4 || values[0] < 0) {
		printk(KERN_INFO "data format is pid@tid@s_class@prio@affinity!\n");
		return -EINVAL;
	}
	if (!values[0] && !values[1] && !values[2] && !values[3] && !values[4]) {
		mutex_lock(&sysfs_store_lock);
		memset(sched_prio_adjusted_info, 0, sizeof(sched_prio_adjusted_info));
		mutex_unlock(&sysfs_store_lock);
		return count;
	}
	if (values[1] <= 0) {
		printk(values[0] ? KERN_INFO "tid value invalid!\n" :
				   KERN_INFO "data format is 0@tid@0@0@0!\n");
		return -EINVAL;
	}
	if (values[0] && ((u32)values[2] > 7 || !((1U << values[2]) & 0x89))) {
		printk(KERN_INFO "policy value invalid!\n");
		return -EINVAL;
	}
	if (values[0] && (u32)(values[3] - 141U) <= 0xffffffd7U) {
		printk(KERN_INFO "thread priority value invalid!\n");
		return -EINVAL;
	}

	mutex_lock(&sysfs_store_lock);
	for (i = 0; i < NBIA_PRIORITY_ENTRIES; i++)
		if (sched_prio_adjusted_info[i * NBIA_PRIORITY_FIELDS + 1] == values[1])
			break;
	if (values[0]) {
		if (i == NBIA_PRIORITY_ENTRIES) {
			i = (u32)ring_array_index % NBIA_PRIORITY_ENTRIES;
			ring_array_index = (u32)ring_array_index + 1;
		}
		entry = &sched_prio_adjusted_info[i * NBIA_PRIORITY_FIELDS];
		memcpy(entry, values, sizeof(values));
		prio_adj_info_data_changed = 1;
	} else {
		if (i < NBIA_PRIORITY_ENTRIES)
			memset(&sched_prio_adjusted_info[i * NBIA_PRIORITY_FIELDS], 0, sizeof(values));
		prio_adj_info_data_changed = 0;
		for (i = 0; i < NBIA_PRIORITY_ENTRIES; i++)
			if (sched_prio_adjusted_info[i * NBIA_PRIORITY_FIELDS]) {
				prio_adj_info_data_changed = 1;
				break;
			}
	}
	mutex_unlock(&sysfs_store_lock);
	return count;
}
