// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tp_alloc_tp_firmware_data(int size)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	struct tpd_firmware_data *fw;
	size_t allocation = (long)size + sizeof(*fw);

	tp_free_tp_firmware_data();
	fw = kzalloc(sizeof(*fw), GFP_KERNEL);
	dev->fw_data = fw;
	if (!fw) {
		pr_err("tpd:alloc struct firmware failed");
		return -ENOMEM;
	}
	fw->data = vmalloc(allocation);
	if (!fw->data) {
		pr_err("tpd: alloc tp_firmware->data failed");
		kfree(fw);
		/* Do not leave a freed pointer in the device state. */
		dev->fw_data = NULL;
		return -ENOMEM;
	}
	fw->size = (long)size;
	memset(fw->data, 0, allocation);
	return 0;
}
