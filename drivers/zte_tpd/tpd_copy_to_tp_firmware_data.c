// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_copy_to_tp_firmware_data(char *data)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	struct tpd_firmware_data *fw = dev->fw_data;
	size_t size;
	u32 position;
	int length, copied;

	if (!fw || !fw->data) {
		pr_err("Need set fw image size first");
		return -ENOMEM;
	}
	size = fw->size;
	if (!size) {
		pr_err("Invalid firmware size");
		return -EINVAL;
	}
	position = dev->fw_data_position;
	if (size <= position)
		return 0;
	length = strlen(data);
	if (size < position + length)
		copied = (int)size - position;
	else
		copied = length;
	memcpy((u8 *)fw->data + dev->fw_data_position, data, (long)copied);
	dev->fw_data_position += copied;
	return copied;
}
