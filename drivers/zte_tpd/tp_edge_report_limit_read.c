// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_edge_report_limit_read(struct file *file, char __user *buffer,
                                   size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char *text;
	size_t length;
	int i;

	if (*pos)
		return 0;
	text = kzalloc(4096, GFP_KERNEL);
	if (!text)
		return -ENOMEM;
	memcpy(text,
		"##############################################################################\n"
		"\n"
		"algo_open, echo algo_open:1 > edge_report_limit\n"
		"jitter_pixel, echo jitter_pixel:10 > edge_report_limit\n"
		"jitter_timer, echo jitter_timer:100 > edge_report_limit\n"
		"click_pixel, echo click_pixel:10 > edge_report_limit\n"
		"long_press_open, echo long_press_open:1 > edge_report_limit\n"
		"long_press_timer, echo long_press_timer:500 > edge_report_limit\n"
		"pixel limit level,user setting. echo 5 > edge_report_limit\n"
		"long_press_pixel, echo long_press_pixel:10,10,20,20 > edge_report_limit\n"
		"\n"
		"##############################################################################\n"
		"\n"
		, 629);
	length = 628;

#define APPEND(...) do { \
	length += snprintf(text + length, 4096 - length, __VA_ARGS__); \
} while (0)
	APPEND("algo_open:%5u\n", dev->algo_open);
	APPEND("jitter_pixel:%5u\n", dev->edge_jitter);
	APPEND("jitter_timer:%5u\n", dev->jitter_timer);
	APPEND("click_pixel:%5u\n", dev->click_pixel);
	APPEND("long_press_open:%5u\n", dev->edge_enabled);
	APPEND("long_press_timer:%5u\n", dev->edge_replay_ms);
	APPEND("pixel limit level:%5u\n", dev->limit_inset_enabled);
	APPEND("click_pixel width:");
	APPEND("%5u", dev->limit_left);
	APPEND("%5u", dev->limit_right);
	APPEND("%5u", dev->limit_top);
	APPEND("%5u", dev->limit_bottom);
	APPEND("\n long_press_pixel:");
	for (i = 0; i < 4; i++)
		APPEND("%5u", dev->long_press_pixels[i]);
	APPEND("\n");
#undef APPEND
	simple_read_from_buffer(buffer, count, pos, text, length);
	kfree(text);
	return length;
}
