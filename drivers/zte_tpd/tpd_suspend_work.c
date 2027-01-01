// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void tpd_suspend_work(struct work_struct *work)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	if (dev->suspend_cb)
		dev->suspend_cb(dev->pm_context);
}
