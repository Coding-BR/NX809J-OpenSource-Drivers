// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void tpd_probe_work_deinit(void)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	pr_info("%s\n", __func__);
	cancel_delayed_work_sync(&dev->probe_work);
}
