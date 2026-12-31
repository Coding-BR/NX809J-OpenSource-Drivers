// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/string.h>
#include <linux/unaligned.h>
#include "nbia_controls.h"
#include "nbia_scp_controls.h"

u8 scp_udata[0x110] __aligned(8);
DEFINE_MUTEX(scp_data_lock);
int sched_nbia_class_persisted_debug;

static u32 nbia_scp_parse(const char *buf)
{
	char input[256];

	strncpy(input, buf, 255);
	input[255] = '\0';
	return nbia_parse_decimal(input);
}

ssize_t sched_class_persisted_debug_show(struct kobject *kobj,
					struct kobj_attribute *attr, char *buf)
{
	unsigned int value;

	mutex_lock(&scp_data_lock);
	value = scp_udata[0x108];
	mutex_unlock(&scp_data_lock);
	return snprintf(buf, 256, "%d", value);
}

ssize_t sched_class_persisted_debug_store(struct kobject *kobj,
					 struct kobj_attribute *attr,
					 const char *buf, size_t count)
{
	s32 value = nbia_scp_parse(buf);

	WRITE_ONCE(sched_nbia_class_persisted_debug, value);
	mutex_lock(&scp_data_lock);
	if (value <= 1)
		scp_udata[0x108] = value != 0;
	mutex_unlock(&scp_data_lock);
	return count;
}

ssize_t sched_class_persisted_active_tms_show(struct kobject *kobj,
					     struct kobj_attribute *attr, char *buf)
{
	u64 value;

	mutex_lock(&scp_data_lock);
	value = get_unaligned((u64 *)(scp_udata + 0xf8));
	mutex_unlock(&scp_data_lock);
	return snprintf(buf, 256, "%llu", (unsigned long long)value);
}

ssize_t sched_class_persisted_active_tms_store(struct kobject *kobj,
					      struct kobj_attribute *attr,
					      const char *buf, size_t count)
{
	u32 value = nbia_scp_parse(buf);

	mutex_lock(&scp_data_lock);
	if (value <= 60000)
		put_unaligned(1000000ULL * value, (u64 *)(scp_udata + 0xf8));
	mutex_unlock(&scp_data_lock);
	return count;
}
