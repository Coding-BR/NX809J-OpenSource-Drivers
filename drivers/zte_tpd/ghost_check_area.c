// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

static bool zte_tpd_within_margin(int coordinate, int maximum, int margin)
{
	return coordinate >= margin && coordinate <= maximum - margin;
}

bool ghost_check_area(const struct point_info_struct *point)
{
	const struct ztp_device *dev = (const void *)(unsigned long)tpd_cdev;
	int x = (u16)point->down_x, y = (u16)point->down_y;
	int mode = (s32)dev->touch_rotation;
	int margin = dev->ghost_margin;

	if (!zte_tpd_within_margin(x, dev->max_x, margin))
		return false;
	if ((mode | 2) == 3 &&
	    !zte_tpd_within_margin(y, dev->max_y, margin))
		return false;

	switch (mode) {
	case 1:
	case 3:
		if (zte_tpd_within_margin(x, dev->max_x, dev->ghost_outer))
			return true;
		return zte_tpd_within_margin(y, dev->max_y, dev->ghost_inner);
	case 2:
		if (y >= dev->ghost_outer)
			return true;
		break;
	case 0:
		if (y <= (int)dev->max_y - dev->ghost_outer)
			return true;
		break;
	default:
		return true;
	}
	return zte_tpd_within_margin(x, dev->max_x, dev->ghost_inner);
}
