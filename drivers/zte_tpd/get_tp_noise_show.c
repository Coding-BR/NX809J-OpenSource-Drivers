// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t get_tp_noise_show(struct file *file, char __user *buffer, size_t count,
                          loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[30] = { 0 };
	int length = 0;

	if (*pos)
		return 0;
	mutex_lock(&dev->cmd_mutex);
	if (dev->slot_noise_read)
		dev->slot_noise_read(dev);
	if (dev->fw_data) {
		length = snprintf(text, sizeof(text), "%zu\n", dev->fw_data->size);
		pr_info("tpd: get tp noise size:%zu.\n", dev->fw_data->size);
	}
	mutex_unlock(&dev->cmd_mutex);
	return simple_read_from_buffer(buffer, count, pos, text, length);
}
