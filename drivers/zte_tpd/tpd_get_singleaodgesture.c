// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_singleaodgesture(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->single_aod_value = tcm->gesture_config_05b4;
	printk(unk_32825, __func__, cdev->single_aod_value);
	printk(unk_3A057, __func__, cdev->single_aod_value);
	return 0;
}
