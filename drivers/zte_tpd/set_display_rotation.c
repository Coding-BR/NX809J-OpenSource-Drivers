// SPDX-License-Identifier: GPL-2.0-only
#include "zte_tpd_proc_number.h"

ssize_t set_display_rotation(struct file *file, const char __user *buffer,
                             size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	unsigned int value;
	size_t length;

	if (ztp_parse_proc_number(buffer, count, &value, &length))
		return -EINVAL;
	dev->touch_rotation = value;
	pr_info("%s: %u\n", __func__, value);
	if (dev->cb_set_display_rotation)
		dev->cb_set_display_rotation(dev, (int)value);
	return length;
}
