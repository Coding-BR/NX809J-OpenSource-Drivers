// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_one_key(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->one_key_value = tcm->resume_gesture_mode_05d4;
	return 0;
}
