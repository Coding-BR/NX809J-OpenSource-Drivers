// SPDX-License-Identifier: GPL-2.0-only
#ifndef ZTE_TPD_STATE_WRITE_H
#define ZTE_TPD_STATE_WRITE_H

#include "defs.h"

/* State commands forward a normalized value to the controller callback. */
#define ZTP_DEFINE_STATE_WRITE(name, slot) \
ssize_t name(struct file *file, const char __user *buffer, size_t count, loff_t *pos) \
{ \
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev; \
	unsigned int value; \
	if (kstrtouint_from_user(buffer, count, 10, &value)) \
		return -EINVAL; \
	pr_info("%s: %u\n", __func__, value); \
	if (dev->slot) \
		dev->slot(dev, !!value); \
	return count; \
}

#endif
