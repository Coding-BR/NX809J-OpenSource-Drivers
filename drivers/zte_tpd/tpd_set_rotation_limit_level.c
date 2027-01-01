// SPDX-License-Identifier: GPL-2.0-only
#include "tpd_syna_settings.h"

int tpd_set_rotation_limit_level(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;
	const char *message;
	u32 delay;
	int result;

	printk(unk_34878, __func__);
	if (!tcm)
		return -EINVAL;
	delay = tpd_syna_command_delay(tcm);
	tcm->display_rotation = value >= 3 ? 3 : value;
	if (tcm->power_state != 1) {
		message = unk_3B5E0;
	} else {
		result = syna_dev_set_display_rotation(tcm, cdev->touch_rotation, delay);
		if (!result)
			return result;
		message = unk_3220D;
	}
	printk(message, __func__, delay);
	return 0;
}
