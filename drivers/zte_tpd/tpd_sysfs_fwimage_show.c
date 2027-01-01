// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tpd_sysfs_fwimage_show(struct file *file, struct kobject *kobj,
			      struct bin_attribute *attr, char *buffer,
			      loff_t offset, size_t count)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	struct tpd_firmware_data *fw = dev->fw_data;
	u32 position;
	size_t size;

	if (!fw || !fw->data) {
		pr_err("Need set fw image size first");
		return -ENOMEM;
	}
	if (!fw->size) {
		pr_err("Invalid firmware size");
		return -EINVAL;
	}
	mutex_lock(&dev->cmd_mutex);
	fw = READ_ONCE(dev->fw_data);
	position = dev->fw_data_position;
	size = fw->size;
	if (size <= position) {
		dev->fw_data_position = 0;
		vfree(fw->data);
		dev->fw_data->data = NULL;
		kfree(dev->fw_data);
		dev->fw_data = NULL;
		pr_info("tpd, tp_firmware free.\n");
		mutex_unlock(&dev->cmd_mutex);
		return 0;
	}
	fw = READ_ONCE(dev->fw_data);
	if (position + count > size)
		count = size - position;
	memcpy(buffer, (u8 *)fw->data + dev->fw_data_position, count);
	dev->fw_data_position += count;
	mutex_unlock(&dev->cmd_mutex);
	return count;
}
