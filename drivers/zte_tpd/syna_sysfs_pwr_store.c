// SPDX-License-Identifier: GPL-2.0-only
#include <linux/device.h>
#include <linux/kobject.h>
#include <linux/string.h>
#include "defs.h"

ssize_t syna_sysfs_pwr_store(struct kobject *kobj, struct kobj_attribute *attr,
			    const char *buf, size_t count)
{
	struct device *dev = kobj_to_dev(kobj->parent->parent);
	struct syna_tcm *tcm = dev_get_drvdata(dev);
	int (*power_cb)(struct device *);

	if (!(tcm->connected & 1)) {
		pr_warn("%s: Device is NOT connected\n", __func__);
		return count;
	}

	if (!strncmp(buf, "resume", 6))
		power_cb = tcm->resume;
	else if (!strncmp(buf, "suspend", 7))
		power_cb = tcm->suspend;
	else {
		pr_warn("%s: Unknown option %s\n", __func__, buf);
		return -EINVAL;
	}

	if (power_cb)
		power_cb(dev);
	return (s32)count;
}
