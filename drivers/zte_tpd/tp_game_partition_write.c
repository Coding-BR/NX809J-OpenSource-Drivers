// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_game_partition_write(struct file *file, const char __user *buffer,
				size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[1025] = { 0 };

	if (count > 1024 || copy_from_user(text, buffer, count))
		return -EINVAL;
	dev->cb_set_game_partition(dev, text);
	snprintf(dev->game_partition, sizeof(dev->game_partition), "%s\n", text);
	return count;
}
