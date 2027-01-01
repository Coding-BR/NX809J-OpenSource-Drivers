// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_wakegesture(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->wake_gesture_value = tcm->gesture_config_05c4;
	return 0;
}
