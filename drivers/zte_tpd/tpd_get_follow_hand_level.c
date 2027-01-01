// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_follow_hand_level(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->follow_hand_value = tcm->touch_level_middle;
	return 0;
}
