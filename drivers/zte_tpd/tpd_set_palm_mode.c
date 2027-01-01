// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_set_palm_mode(struct ztp_device *dev, int value)
{
	dev->syna->large_area_report_enabled = value;
	pr_info("%s: %d\n", __func__, value);
	return 0;
}
