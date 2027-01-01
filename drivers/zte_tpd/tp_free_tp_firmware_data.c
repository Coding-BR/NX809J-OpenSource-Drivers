// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void tp_free_tp_firmware_data(void)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	if (dev->fw_data) {
		if (dev->fw_data->data) {
			vfree(dev->fw_data->data);
			dev->fw_data->data = NULL;
			dev->fw_data->size = 0;
		}
		kfree(dev->fw_data);
		dev->fw_data = NULL;
	}
	dev->fw_data_position = 0;
}
