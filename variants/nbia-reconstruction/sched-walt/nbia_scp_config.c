// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/printk.h>
#include <linux/sched/clock.h>
#include <linux/string.h>
#include <linux/unaligned.h>
#include "nbia_scp_controls.h"
#include "nbia_sysfs_extra.h"

#define SCP_MODE 0
#define SCP_COUNT 4
#define SCP_ENTRIES 8
#define SCP_ENTRY_SIZE 24
#define SCP_ACTIVE 0xf8
#define SCP_START 0x100
#define SCP_DEBUG 0x108

static s32 scp_read_int(unsigned int offset)
{
	return (s32)get_unaligned((u32 *)(scp_udata + offset));
}

static void scp_write_int(unsigned int offset, u32 value)
{
	put_unaligned(value, (u32 *)(scp_udata + offset));
}

static void scp_reset(u64 active, bool restore_debug)
{
	memset(scp_udata, 0, sizeof(scp_udata));
	put_unaligned(active, (u64 *)(scp_udata + SCP_ACTIVE));
	if (restore_debug)
		scp_udata[SCP_DEBUG] = READ_ONCE(sched_nbia_class_persisted_debug) != 0;
}

ssize_t sched_class_persisted_show(struct kobject *kobj, struct kobj_attribute *attr,
				  char *buf)
{
	char output[256];

	mutex_lock(&scp_data_lock);
	snprintf(output, sizeof(output), "scp_data:%d.%d\n",
		 scp_read_int(SCP_MODE), scp_read_int(SCP_COUNT));
	mutex_unlock(&scp_data_lock);
	return snprintf(buf, 256, "%s\n", output);
}

ssize_t sched_class_persisted_store(struct kobject *kobj, struct kobj_attribute *attr,
				   const char *buf, size_t count)
{
	char input[1024], *cursor, *token;
	u64 active;
	unsigned int index = 0, groups = 0;

	strncpy(input, buf, sizeof(input) - 1);
	input[sizeof(input) - 1] = '\0';
	printk(KERN_INFO "sched_class_persisted-buf:%s\n", buf);
	if (!strchr(input, '@')) {
		printk(KERN_INFO "sched_class_persisted_store finish\n");
		return count;
	}

	mutex_lock(&scp_data_lock);
	active = get_unaligned((u64 *)(scp_udata + SCP_ACTIVE));
	cursor = input;
	while ((token = strsep(&cursor, "@")) != NULL) {
		char *fields, *field;
		unsigned int part, base;
		s32 value;

		token = skip_spaces(token);
		if (!index) {
			value = atoi(token);
			if (scp_read_int(SCP_MODE) && value) {
				printk(KERN_INFO "sched_class_persisted----scpdata pid exists;clear first!\n");
				scp_reset(active, true);
			}
			scp_write_int(SCP_MODE, value);
			if (scp_udata[SCP_DEBUG] == 1)
				printk(KERN_INFO "sched_class_persisted----uspspace set pid:%d!\n", value);
		} else if (!scp_read_int(SCP_MODE)) {
			if (scp_udata[SCP_DEBUG] == 1)
				printk(KERN_INFO "sched_class_persisted----uspspace want reset scpdata!\n");
			scp_reset(active, true);
			break;
		} else if (index == 1) {
			if (!*token) {
				scp_reset(active, true);
				break;
			}
			value = atoi(token);
			scp_write_int(SCP_COUNT, value);
			put_unaligned(sched_clock(), (u64 *)(scp_udata + SCP_START));
			if (scp_udata[SCP_DEBUG] == 1)
				printk(KERN_INFO "sched_class_persisted----uspspace set tcomm_sz:%d!\n", value);
			if (value >= 11) {
				scp_reset(active, true);
				printk(KERN_INFO "sched_class_persisted----tname_size value invalid;max value is:%d!\n", 10);
				break;
			}
		} else {
			if (!*token) {
				scp_reset(active, true);
				break;
			}
			if ((s32)groups >= scp_read_int(SCP_COUNT) || !strchr(token, ':'))
				goto next;
			if (groups >= 10) {
				scp_reset(active, false);
				break;
			}
			if (scp_udata[SCP_DEBUG] == 1)
				printk(KERN_INFO "sched_class_persisted----uspspace add thread:%s\n", token);
			base = SCP_ENTRIES + groups * SCP_ENTRY_SIZE;
			fields = token;
			for (part = 0; (field = strsep(&fields, ":")) != NULL; part++) {
				u32 number;

				if (!*field) {
					scp_reset(active, false);
					goto finish;
				}
				if (part >= 3)
					continue;
				if (!part) {
					strncpy((char *)scp_udata + base, field, 16);
					if (scp_udata[SCP_DEBUG] == 1) {
						char name[17];

						memcpy(name, scp_udata + base, 16);
						name[16] = '\0';
						printk(KERN_INFO "sched_class_persisted----index:%d,comm:%s\n",
						       groups, name);
					}
					continue;
				}
				number = (u32)atoi(field);
				scp_write_int(base + 16 + (part - 1) * 4, number);
				if (scp_udata[SCP_DEBUG] == 1) {
					if (part == 1)
						printk(KERN_INFO "sched_class_persisted----index:%d, sched_policy:%d\n",
						       groups, number);
					else
						printk(KERN_INFO "sched_class_persisted----index:%d,priority:%d\n",
						       groups, number);
				}
				if ((part == 1 && number >= 3) ||
				    (part == 2 && (number > 140 ||
				     (number >= 100 && scp_read_int(base + 16))))) {
					if (scp_udata[SCP_DEBUG] == 1) {
						if (part == 1)
							printk(KERN_INFO "sched_class_persisted----index:%d, sched_policy-invalid\n", groups);
						else
							printk(KERN_INFO "sched_class_persisted----index:%d,priority-invalid\n", groups);
					}
					scp_reset(active, true);
					goto finish;
				}
			}
			if (scp_udata[SCP_DEBUG] == 1) {
				char name[17];

				memcpy(name, scp_udata + base, 16);
				name[16] = '\0';
				printk(KERN_INFO "sched_class_persisted----scp_udata.tid_comms thread name:%s \n", name);
			}
			groups++;
		}
next:
		index++;
	}
finish:
	mutex_unlock(&scp_data_lock);
	printk(KERN_INFO "sched_class_persisted_store finish\n");
	return count;
}
