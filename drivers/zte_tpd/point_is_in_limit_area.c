// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

bool point_is_in_limit_area(u16 x, u16 y)
{
	const struct ztp_device *dev = (const void *)(unsigned long)tpd_cdev;
	u32 mode = dev->touch_rotation;
	int max_x = dev->max_x;
	int i;

	if ((mode | 2) == 3) {
		return x < dev->limit_left || x > max_x - dev->limit_right ||
		       y < dev->limit_top || y > (int)dev->max_y - dev->limit_bottom;
	}
	if (x < dev->limit_left || x > max_x - dev->limit_right)
		return true;

	/* In portrait mode an active contact widens the side limits. */
	if (!mode &&
	    (x < (3U * dev->limit_landscape_left >> 1) ||
	     (int)x > max_x - (int)(3U * dev->limit_landscape_right >> 1))) {
		for (i = 0; i < 9; i++)
			if (point_report_info[i].field_83 & 1)
				return true;
		if (point_report_info[9].field_83 == 1)
			return true;
	}
	if (!dev->limit_inset_enabled || dev->limit_y_start >= y)
		return false;

	return x < dev->limit_inset || x > max_x - (int)dev->limit_inset;
}
