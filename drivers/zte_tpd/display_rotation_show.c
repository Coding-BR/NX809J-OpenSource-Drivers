// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t display_rotation_show(struct file *file, char __user *buffer,
                              size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[30] = { 0 };
	int length;

	if (*pos)
		return 0;
	pr_info("%s: %u\n", __func__, dev->touch_rotation);
	length = snprintf(text, sizeof(text), "display rotation: %d\n",
			  (int)dev->touch_rotation);
	return simple_read_from_buffer(buffer, count, pos, text, length);
}
