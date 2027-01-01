// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_set_screen_off_awake(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;

	tcm->resume_state_05f4 = value;
	if (tcm->power_state == 1) {
		tcm->resume_state_05f0 = value;
		is_screen_off_awake_mode = value;
	} else {
		printk(unk_3B5E0, __func__);
	}
	return 0;
}
