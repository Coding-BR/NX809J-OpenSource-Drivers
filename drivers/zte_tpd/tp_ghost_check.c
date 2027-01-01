// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include <linux/vmalloc.h>

bool tp_ghost_check(void)
{
	struct ztp_device *dev = (void *)(unsigned long)tpd_cdev;
	char *message = vmalloc(2048);
	unsigned int active = 0, total, threshold;
	u16 sum = 0;
	int i, single = -1;
	bool multi = false;
	size_t used;

	if (!message) {
		printk(KERN_NOTICE "tpd: log_buffer malloc fail");
		return false;
	}
	for (i = 0; i < ARRAY_SIZE(point_report_info); i++)
		active += !!point_report_info[i].ghost_active;
	total = (s32)dev->active_touch_count > (int)active ?
		dev->active_touch_count : active;
	threshold = total > 2 ? dev->ghost_multi_count : dev->ghost_single_count;

	for (i = 0; i < ARRAY_SIZE(point_report_info); i++) {
		struct point_info_struct *point = &point_report_info[i];

		if (i == dev->ghost_ignore_id)
			continue;
		if (point->ghost_count >= threshold) {
			single = i;
			break;
		}
		sum += point->ghost_active;
		if (active >= 6 && sum > active * threshold) {
			multi = true;
			break;
		}
	}
	if (single < 0 && !multi) {
		vfree(message);
		return false;
	}

	if (multi)
		used = snprintf(message, 2048, "multi ghost detect,ghost_count:%d. ", sum);
	else
		used = snprintf(message, 2048, "single ghost detect,touch id:%d, count:%d ",
				single, point_report_info[single].ghost_count);
	used += snprintf(message + used, 2048 - used, "point_down_num: %d.", total);
	for (i = 0; i < ARRAY_SIZE(point_report_info); i++) {
		struct point_info_struct *point = &point_report_info[i];

		if (!point->ghost_active)
			continue;
		used += snprintf(message + used, 2048 - used, " point[%d] down: %d, %d. ",
				 i, point->down_x, point->down_y);
		used += snprintf(message + used, 2048 - used, " point[%d] up: %d, %d. ",
				 i, point->up_x, point->up_y);
	}
	printk(KERN_NOTICE "tpd: %s:%s", "tp_ghost_check", message);
	if (dev->ztp_zlog_buffer)
		snprintf(dev->ztp_zlog_buffer, 2048, "%s", message);
	tpd_zlog_record_notify(TP_GHOST_ERROR_NO);
	vfree(message);
	return true;
}
