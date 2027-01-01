// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void tpd_resume_work(struct work_struct *work)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	if (dev->resume_cb) {
		dev->resume_cb(dev->pm_context);
		dev->ghost_reset_count = 0;
	}
}
