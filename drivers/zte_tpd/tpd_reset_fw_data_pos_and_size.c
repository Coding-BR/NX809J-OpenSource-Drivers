// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* The caller must have allocated fw_data before finalizing the image. */
void tpd_reset_fw_data_pos_and_size(void)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	dev->fw_data->size = dev->fw_data_position;
	dev->fw_data_position = 0;
}
