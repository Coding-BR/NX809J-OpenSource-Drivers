// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t get_finger_lock_flag(struct file *file, char __user *buffer,
                             size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[16] = { 0 };
	int length;

	if (*pos)
		return 0;
	pr_info("%s: %u\n", __func__, dev->finger_lock_value);
	length = snprintf(text, 10, "%u\n", dev->finger_lock_value);
	return simple_read_from_buffer(buffer, count, pos, text, length);
}
