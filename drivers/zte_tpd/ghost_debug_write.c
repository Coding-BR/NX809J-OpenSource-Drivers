// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t ghost_debug_write(struct file *file, const char __user *buffer,
			  size_t count, loff_t *pos)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	char text[101] = { 0 };
	char *cursor = text, *token;
	u16 values[10] = { 0 };
	unsigned int number;
	size_t length = min_t(size_t, count, 100);
	int index = 0;

	if (buffer && zte_inline_copy_from_user(text, buffer, length))
		return -EINVAL;
	while (index < ARRAY_SIZE(values) && (token = strsep(&cursor, ","))) {
		if (!kstrtouint(token, 10, &number))
			values[index++] = number;
	}
	ztp->ghost_single_time = values[0];
	ztp->ghost_multi_time = values[1];
	ztp->ghost_single_count = values[2];
	ztp->ghost_multi_count = values[3];
	ztp->ghost_start_time = values[4];
	ztp->ghost_ignore_id = values[5];
	ztp->ghost_margin = values[6];
	ztp->ghost_inner = values[7];
	ztp->ghost_outer = values[8];
	return length;
}
