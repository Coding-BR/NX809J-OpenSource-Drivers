// SPDX-License-Identifier: GPL-2.0-only
#include "tpd_syna_settings.h"

int tpd_set_play_game(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;
	const char *message;
	u32 delay;

	printk(unk_34878, __func__);
	if (!tcm)
		return -EINVAL;
	delay = tpd_syna_command_delay(tcm);
	if (tcm->power_state != 1) {
		message = unk_3B5E0;
	} else if ((int)tcm->play_game_mode == value) {
		message = unk_32D58;
	} else {
		tcm->play_game_mode = value;
		if (syna_dev_set_play_game(tcm, value, delay) >= 0)
			return cdev->touch_rotation;
		message = unk_34BC7;
	}
	printk(message, __func__, delay);
	return cdev->touch_rotation;
}
