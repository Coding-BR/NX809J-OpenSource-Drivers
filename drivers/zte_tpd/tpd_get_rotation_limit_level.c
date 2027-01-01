// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_rotation_limit_level(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->rotation_limit_value = tcm->display_rotation;
	return 0;
}
