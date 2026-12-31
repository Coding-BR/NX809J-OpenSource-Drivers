// SPDX-License-Identifier: GPL-2.0-only
#include <linux/bitmap.h>
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/mutex.h>
#include <linux/rcupdate.h>
#include <linux/string.h>
#include "nbia_controls.h"
#include "nbia_migrate.h"
#include "walt.h"

int sched_early_up_migrate[8];
int sched_early_down_migrate[8];
static DEFINE_MUTEX(ud_value_data_lock);
/* Only the debug byte has been identified in the stock SCP state. */
u8 scp_udata[0x110];

static_assert(offsetof(struct walt_sched_cluster, cpus) -
	      offsetof(struct walt_sched_cluster, list) == 16);
static_assert(sizeof(cpumask_t) == sizeof(unsigned long));

static unsigned int nbia_get_early(unsigned int cpu, bool up)
{
	unsigned int value;

	/* Reject every out-of-range index, including negative values cast to unsigned. */
	if (cpu >= 8)
		return 0;
	value = READ_ONCE((up ? sched_early_up_migrate : sched_early_down_migrate)[cpu]);
	if (READ_ONCE(scp_udata[0x108]) == 1) {
		if (up)
			printk(KERN_INFO "[get_early_up_migrate] index:%d up_migrate:%d\n", cpu, value);
		else
			printk(KERN_INFO "[get_early_down_migrate] index:%d down_migrate:%d\n", cpu, value);
	}
	return value;
}

unsigned int get_early_up_migrate(unsigned int cpu)
{
	return nbia_get_early(cpu, true);
}

unsigned int get_early_down_migrate(unsigned int cpu)
{
	return nbia_get_early(cpu, false);
}

ssize_t show_updown_migrate_handle(struct kobject *kobj, struct kobj_attribute *attr,
				  char *buf, bool up)
{
	const int *values = up ? sched_early_up_migrate : sched_early_down_migrate;
	int cpu, len = 0;

	mutex_lock(&ud_value_data_lock);
	for (cpu = 0; cpu < 8; cpu++)
		len += scnprintf(buf + len, 4096 - len, " %d", values[cpu]);
	len += scnprintf(buf + len, 4096 - len, "\n");
	mutex_unlock(&ud_value_data_lock);
	return len;
}

ssize_t store_updown_migrate_handle(struct kobject *kobj, struct kobj_attribute *attr,
				   const char *buf, size_t count, bool up)
{
	struct walt_sched_cluster *cluster;
	int values[3] = { -1, 0, 0 };
	int *target = up ? sched_early_up_migrate : sched_early_down_migrate;
	char input[256], *cursor, *token;
	unsigned int index = 0;
	int updated[8], cpu, ret = 0;

	strncpy(input, buf, 255);
	input[255] = '\0';
	printk(KERN_INFO "store_updown_migrate_handle-buf:%s is_u:%d \n", input, up);
	if (!strchr(input, '@'))
		return count;
	cursor = input;
	while (cursor && index < 3) {
		token = strsep(&cursor, "@");
		if (token && *token)
			values[index++] = (s32)nbia_parse_decimal(token);
	}
	if (values[0] < 0 || values[1] < 0 || values[2] < 0)
		return -EINVAL;

	mutex_lock(&ud_value_data_lock);
	memcpy(updated, target, sizeof(updated));
	index = 0;
	rcu_read_lock();
	for_each_sched_cluster(cluster) {
		unsigned long bits = cpumask_bits(&cluster->cpus)[0] & 0xffffffffUL;

		if (index >= 3) {
			ret = -EINVAL;
			break;
		}
		for_each_set_bit(cpu, &bits, 32) {
			if (cpu >= 8) {
				ret = -EINVAL;
				break;
			}
			updated[cpu] = values[index];
			if (up)
				printk(KERN_INFO "store_updown_migrate_handle update cpu:%d up-migrate-value:%d is_u:%d \n",
				       cpu, values[index], 1);
			else
				printk(KERN_INFO "store_updown_migrate_handle update cpu:%d down-migrate-value:%d is_u:%d \n",
				       cpu, values[index], 0);
		}
		if (ret || (int)++index >= num_sched_clusters - 1)
			break;
	}
	rcu_read_unlock();
	if (!ret)
		for (cpu = 0; cpu < 8; cpu++)
			WRITE_ONCE(target[cpu], updated[cpu]);
	mutex_unlock(&ud_value_data_lock);
	if (ret)
		return ret;
	return count;
}

ssize_t sched_early_upmigrate_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	return show_updown_migrate_handle(kobj, attr, buf, true);
}

ssize_t sched_early_downmigrate_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	return show_updown_migrate_handle(kobj, attr, buf, false);
}

ssize_t sched_early_upmigrate_store(struct kobject *kobj, struct kobj_attribute *attr,
				   const char *buf, size_t count)
{
	return store_updown_migrate_handle(kobj, attr, buf, count, true);
}

ssize_t sched_early_downmigrate_store(struct kobject *kobj, struct kobj_attribute *attr,
				     const char *buf, size_t count)
{
	return store_updown_migrate_handle(kobj, attr, buf, count, false);
}
