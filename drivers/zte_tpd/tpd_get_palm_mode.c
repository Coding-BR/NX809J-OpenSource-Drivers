// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_palm_mode(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->palm_mode_value = tcm->large_area_report_enabled;
	return 0;
}
