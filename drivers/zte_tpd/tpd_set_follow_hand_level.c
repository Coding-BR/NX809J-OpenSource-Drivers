// SPDX-License-Identifier: GPL-2.0-only
#include "tpd_syna_settings.h"

int tpd_set_follow_hand_level(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;
	u32 delay;
	int level = value >= 4 ? 4 : value;
	const char *message;

	printk(unk_34878, __func__);
	if (!tcm)
		return -EINVAL;
	delay = tpd_syna_command_delay(tcm);
	tcm->touch_level_middle = level;
	if (tcm->power_state == 1) {
		if (syna_dev_set_follow_hand_level(tcm, level, delay) >= 0)
			return 0;
		message = unk_3585A;
	} else {
		message = unk_3B5E0;
	}
	printk(message, __func__, delay);
	return 0;
}
