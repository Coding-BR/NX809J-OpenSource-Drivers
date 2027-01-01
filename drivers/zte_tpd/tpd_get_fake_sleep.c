// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_fake_sleep(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->fake_sleep_value = tcm->resume_state_05e8;
	return 0;
}
