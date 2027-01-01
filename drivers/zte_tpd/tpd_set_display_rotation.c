// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_set_display_rotation(struct ztp_device *cdev, int rotation)
{
	struct syna_tcm *syna = cdev->syna;
	unsigned int delay;
	int attempt;

	if (!syna)
		return -EINVAL;
	if (syna->hw_if->irq_id && (syna->hw_if->irq_enabled & 1))
		delay = 0;
	else
		delay = syna->tcm_dev->command_delay_ms;

	cdev->touch_rotation = rotation;
	syna->resume_rotation_0608 = rotation;
	for (attempt = 0; attempt < 5; attempt++) {
		if (READ_ONCE(syna->power_state) == 1)
			break;
		msleep(200);
	}
	if (attempt == 5)
		return -EINVAL;

	/* The original returns the stored rotation even if the command fails. */
	syna_dev_set_display_rotation(syna, rotation, delay);
	return cdev->touch_rotation;
}
