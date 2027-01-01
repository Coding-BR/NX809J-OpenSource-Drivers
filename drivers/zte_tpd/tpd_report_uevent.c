// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kobject.h>
#include "defs.h"

void tpd_report_uevent(unsigned char value)
{
	struct ztp_device *tpd = (void *)(unsigned long)tpd_cdev;
	char *env[] = { NULL, NULL };

	switch (value) {
	case 0:
		env[0] = "single_tap=true";
		break;
	case 1:
		env[0] = "double_tap=true";
		break;
	case 2:
		env[0] = "pen_capacity_low=true";
		break;
	default:
		return;
	}
	if (!tpd || !tpd->touch_pdev)
		return;
	kobject_uevent_env(&tpd->touch_pdev->dev.kobj, KOBJ_CHANGE, env);
}
