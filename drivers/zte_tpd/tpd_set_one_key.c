// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_set_one_key(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;

	printk(unk_34878, __func__);
	if (!tcm)
		return -EINVAL;
	tcm->resume_gesture_mode_05d4 = value;
	cdev->one_key_value = value;
	return 0;
}
