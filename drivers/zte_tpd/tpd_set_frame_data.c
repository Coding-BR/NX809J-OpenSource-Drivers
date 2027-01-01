// SPDX-License-Identifier: GPL-2.0-only
#include "tpd_syna_settings.h"

int tpd_set_frame_data(struct ztp_device *cdev, int value)
{
	struct syna_tcm *tcm = cdev->syna;
	const char *message;
	u32 delay;

	printk(unk_34878, __func__);
	if (!tcm)
		return -EINVAL;
	delay = tpd_syna_command_delay(tcm);
	if (tcm->power_state == 1) {
		tcm->frame_capture_enabled = value;
		zte_reset_frame_list(tcm);
		if (syna_dev_get_frame_data(tcm, value, delay) >= 0)
			return 0;
		message = unk_345B2;
	} else {
		message = unk_3B5E0;
	}
	printk("%s", message);
	return 0;
}
