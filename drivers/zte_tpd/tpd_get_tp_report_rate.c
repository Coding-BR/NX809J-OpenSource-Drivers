// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_tp_report_rate(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->report_rate_value = tcm->default_report_rate;
	return 0;
}
