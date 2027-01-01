// SPDX-License-Identifier: GPL-2.0-only
ssize_t tpfwupgrade_store(struct file *file, const char __user *buffer,
			 size_t count, loff_t *offset)
{
	struct ztp_device *cdev = (struct ztp_device *)tpd_cdev;
	struct tpd_firmware_data *fw;
	unsigned int value;
	ssize_t result = count;

	if (kstrtouint_from_user(buffer, count, 10, &value))
		return -EINVAL;
	if (!cdev)
		return -ENODEV;

	printk("\0015tpd: %s val %d.\n", "tpfwupgrade_store", value);
	mutex_lock(&cdev->cmd_mutex);
	fw = cdev->fw_data;
	if (value >= 11) {
		if (fw) {
			if (fw->data)
				vfree(fw->data);
			kfree(fw);
		}
		cdev->fw_data = NULL;
		cdev->fw_data_position = 0;
		fw = kmalloc(sizeof(*fw), GFP_KERNEL);
		cdev->fw_data = fw;
		if (!fw) {
			printk("\0013tpd:alloc struct firmware failed");
			result = -ENOMEM;
			goto unlock;
		}
		fw->data = vmalloc((size_t)value + sizeof(*fw));
		if (!fw->data) {
			printk("\0013tpd: alloc tp_firmware->data failed");
			kfree(fw);
			cdev->fw_data = NULL;
			result = -ENOMEM;
			goto unlock;
		}
		fw->size = value;
		memset(fw->data, 0, (size_t)value + sizeof(*fw));
	} else if (fw) {
		if (cdev->fw_upgrade) {
			cdev->fw_upgrade(cdev, NULL, 0);
			fw = cdev->fw_data;
		}
		if (fw) {
			if (fw->data)
				vfree(fw->data);
			fw->data = NULL;
			kfree(fw);
		}
		cdev->fw_data = NULL;
		cdev->fw_data_position = 0;
	}
unlock:
	mutex_unlock(&cdev->cmd_mutex);
	return result;
}
