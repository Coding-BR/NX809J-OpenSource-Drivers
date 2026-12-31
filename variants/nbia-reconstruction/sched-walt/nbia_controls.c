// SPDX-License-Identifier: GPL-2.0-only
#include <linux/ctype.h>
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/printk.h>
#include <linux/string.h>
#include "nbia_boost.h"
#include "nbia_controls.h"
#include "nbia_ring.h"

struct nbia_ring *r_buffer;
DEFINE_MUTEX(r_buffer_lock);
int sched_nbia_queuework_enable = 1;
int sched_nbia_rate_tns;

/* The stock interface accepts a signed decimal prefix and wraps at 32 bits. */
u32 nbia_parse_decimal(const char *input)
{
	u32 value = 0;
	bool negative = false;

	while (isspace(*input))
		input++;
	if (*input == '-' || *input == '+') {
		negative = *input == '-';
		input++;
	}
	while (*input >= '0' && *input <= '9') {
		value = value * 10 + *input - '0';
		input++;
	}
	return negative ? 0U - value : value;
}

static void nbia_control_copy(char dest[256], const char *src)
{
	strncpy(dest, src, 255);
	dest[255] = '\0';
}

ssize_t sched_nbia_debug_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	return snprintf(buf, 256, "%d", READ_ONCE(sched_nbia_debug));
}

ssize_t sched_nbia_debug_store(struct kobject *kobj, struct kobj_attribute *attr,
			      const char *buf, size_t count)
{
	char input[256];
	s32 value;

	nbia_control_copy(input, buf);
	value = nbia_parse_decimal(input);
	if (value <= 1)
		WRITE_ONCE(sched_nbia_debug, value);
	return count;
}

ssize_t sched_nbia_queuework_enable_show(struct kobject *kobj, struct kobj_attribute *attr,
					char *buf)
{
	return snprintf(buf, 256, "%d", READ_ONCE(sched_nbia_queuework_enable));
}

ssize_t sched_nbia_queuework_enable_store(struct kobject *kobj, struct kobj_attribute *attr,
					 const char *buf, size_t count)
{
	char input[256];
	s32 value;

	nbia_control_copy(input, buf);
	printk(KERN_INFO "sched_nbia_queuework_enable_store-buf:%s \n", input);
	value = nbia_parse_decimal(input);
	if (value <= 1) {
		WRITE_ONCE(sched_nbia_queuework_enable, value);
		mutex_lock(&r_buffer_lock);
		if (r_buffer)
			clear(r_buffer);
		mutex_unlock(&r_buffer_lock);
	}
	return count;
}

ssize_t sched_nbia_rate_tns_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	return snprintf(buf, 256, "%d", READ_ONCE(sched_nbia_rate_tns));
}

ssize_t sched_nbia_rate_tns_store(struct kobject *kobj, struct kobj_attribute *attr,
				 const char *buf, size_t count)
{
	char input[256];
	u32 value;

	nbia_control_copy(input, buf);
	printk(KERN_INFO "sched_nbia_rate_tns_store-buf:%s \n", input);
	value = nbia_parse_decimal(input);
	if (value <= 1000000000U)
		WRITE_ONCE(sched_nbia_rate_tns, (int)value);
	return count;
}

ssize_t sched_nbia_rbuffer_size_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	int size;

	mutex_lock(&r_buffer_lock);
	if (!r_buffer) {
		mutex_unlock(&r_buffer_lock);
		return 0;
	}
	size = getSize(r_buffer);
	mutex_unlock(&r_buffer_lock);
	return snprintf(buf, 256, "%d", size);
}

ssize_t sched_nbia_rbuffer_size_store(struct kobject *kobj, struct kobj_attribute *attr,
				     const char *buf, size_t count)
{
	char input[256];
	u32 value;

	nbia_control_copy(input, buf);
	printk(KERN_INFO "sched_nbia_rbuffer_size_store-buf:%s \n", input);
	value = nbia_parse_decimal(input);
	if (((value - 1) >> 4) <= 0x270) {
		mutex_lock(&r_buffer_lock);
		if (r_buffer) {
			setSize(r_buffer, value);
			clear(r_buffer);
		}
		mutex_unlock(&r_buffer_lock);
	}
	return count;
}
