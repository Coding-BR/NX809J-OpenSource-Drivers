// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_set_singlefpgesture(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;
	u32 fp;

	if (tcm->power_state == 1) {
		fp = value > 0;
		tcm->gesture_config_05b8 = fp;
		tcm->gesture_config_05b0 = tcm->gesture_config_05b4 | fp |
					  tcm->gesture_config_05bc;
	} else {
		printk(unk_3B5E0, __func__);
		fp = tcm->gesture_config_05b8;
	}
	printk(unk_3526D, __func__, fp);
	printk(unk_33365, __func__, tcm->gesture_config_05b4);
	printk(unk_35831, __func__, tcm->gesture_config_05b0);
	return 0;
}
