// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_enable_wakegesture(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;

	if (tcm->power_state == 1)
		tcm->gesture_config_05c4 = value;
	else
		printk(unk_3B5E0, __func__);
	return 0;
}
