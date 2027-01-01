// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t ghost_debug_read(struct file *file, char __user *buffer, size_t count,
			 loff_t *pos)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	char *text;
	size_t length = 250;

	if (*pos)
		return 0;
	text = kzalloc(4096, GFP_KERNEL);
	if (!text)
		return -ENOMEM;
	memcpy(text,
		"#######################################\n"
		"\n"
		"single_time,multi_time,single_count,multi_count,start_time,ignore_id,ignore_edge_area,ignore_corner_x,ignore_corner_y \n"
		"echo 25,20,5,8,35,9,3201,801,801 > ghost_debug \n"
		"\n"
		"#######################################\n"
		"\n"

		, 250);
#define GHOST_APPEND(fmt, value) do { \
	length += snprintf(text + length, 4096 - length, fmt, value); \
} while (0)
	GHOST_APPEND("ghost_check_single_time is %d\n", (int)ztp->ghost_single_time);
	GHOST_APPEND("ghost_check_multi_time is %d\n", (int)ztp->ghost_multi_time);
	GHOST_APPEND("ghost_check_single_count is %d\n", (int)ztp->ghost_single_count);
	GHOST_APPEND("ghost_check_multi_count is %d\n", (int)ztp->ghost_multi_count);
	GHOST_APPEND("ghost_check_start_time is %d\n", (int)ztp->ghost_start_time);
	GHOST_APPEND("ghost_check_ignore_id is %d\n", (int)ztp->ghost_ignore_id);
	GHOST_APPEND("ghost_check_ignore_edge_area is %d\n", (int)ztp->ghost_margin);
	GHOST_APPEND("ghost_check_ignore_corner_x is %d\n", (int)ztp->ghost_inner);
	GHOST_APPEND("ghost_check_ignore_corner_y is %d\n", (int)ztp->ghost_outer);
#undef GHOST_APPEND
	simple_read_from_buffer(buffer, count, pos, text, length);
	kfree(text);
	return length;
}
