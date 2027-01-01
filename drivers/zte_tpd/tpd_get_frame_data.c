// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_frame_data(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->frame_data_value = tcm->frame_capture_enabled;
	return 0;
}
