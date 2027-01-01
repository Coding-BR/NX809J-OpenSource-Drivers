// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_game_partition_read(struct file *file, char __user *buffer,
			       size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[1024];
	int length;

	if (*pos)
		return 0;
	pr_info("%s: %s\n", __func__, dev->game_partition);
	length = snprintf(text, sizeof(text), "%s\n", dev->game_partition);
	return simple_read_from_buffer(buffer, count, pos, text, length);
}
