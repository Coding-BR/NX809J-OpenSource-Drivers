// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t get_tp_noise_store(struct file *file, const char __user *buffer,
                           size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	mutex_lock(&dev->cmd_mutex);
	if (dev->fw_data) {
		if (dev->fw_data->data) {
			vfree(dev->fw_data->data);
			dev->fw_data->data = NULL;
		}
		kfree(dev->fw_data);
		dev->fw_data = NULL;
	}
	dev->fw_data_position = 0;
	mutex_unlock(&dev->cmd_mutex);
	return count;
}
