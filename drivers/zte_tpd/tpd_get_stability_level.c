// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_stability_level(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->stability_value = tcm->touch_level_high;
	return 0;
}
