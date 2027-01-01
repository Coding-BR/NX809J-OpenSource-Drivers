// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_screen_off_awake(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->screen_off_awake_value = tcm->resume_state_05f0;
	return 0;
}
