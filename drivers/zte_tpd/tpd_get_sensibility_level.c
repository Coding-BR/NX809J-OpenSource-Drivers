// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_sensibility_level(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->sensibility_value = tcm->touch_level_low;
	return 0;
}
