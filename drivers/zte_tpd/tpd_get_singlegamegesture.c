// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_singlegamegesture(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->single_game_value = tcm->gesture_config_05b8;
	printk(unk_32D26, __func__, tcm->gesture_config_05bc);
	printk(unk_3CE17, __func__, cdev->single_game_value);
	return 0;
}
