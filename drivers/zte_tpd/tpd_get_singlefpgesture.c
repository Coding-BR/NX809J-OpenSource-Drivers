// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_singlefpgesture(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->single_fp_value = tcm->gesture_config_05b8;
	printk(unk_3A696, __func__, cdev->single_fp_value);
	printk(unk_39C51, __func__, cdev->single_fp_value);
	return 0;
}
