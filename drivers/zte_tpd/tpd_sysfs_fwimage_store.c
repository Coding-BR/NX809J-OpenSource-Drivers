// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tpd_sysfs_fwimage_store(struct file *file, struct kobject *kobj,
			       struct bin_attribute *attr, char *buffer,
			       loff_t offset, size_t count)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	struct tpd_firmware_data *fw = dev->fw_data;
	u32 position;
	size_t copied;

	if (!fw || !fw->data) {
		pr_err("Need set fw image size first");
		return -ENOMEM;
	}
	if (!fw->size) {
		pr_err("Invalid firmware size");
		return -EINVAL;
	}
	position = dev->fw_data_position;
	if (fw->size <= position) {
		dev->fw_data_position = 0;
		return -EINVAL;
	}
	copied = position + count <= fw->size ? count : fw->size - position;
	pr_info("tpd: cdev->fw_data_pos: %d, count:%zu\n", position, copied);
	mutex_lock(&dev->cmd_mutex);
	fw = READ_ONCE(dev->fw_data);
	memcpy((u8 *)fw->data + dev->fw_data_position, buffer, copied);
	dev->fw_data_position += copied;
	mutex_unlock(&dev->cmd_mutex);
	return copied;
}
