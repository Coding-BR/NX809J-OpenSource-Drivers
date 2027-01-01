// SPDX-License-Identifier: GPL-2.0-only
#include "zte_tpd_proc_number.h"

ssize_t tp_sensibility_level_write(struct file *file, const char __user *buffer,
                                  size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	unsigned int value;
	size_t length;

	if (ztp_parse_proc_number(buffer, count, &value, &length))
		return -EINVAL;
	dev->sensibility_value = value;
	pr_info("%s: %u\n", __func__, dev->sensibility_value);
	if (dev->cb_set_sensibility_level)
		dev->cb_set_sensibility_level(dev, value);
	return length;
}
