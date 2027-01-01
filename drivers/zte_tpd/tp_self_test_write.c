// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_self_test_write(struct file *file, const char __user *buffer,
			  size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	if (tp_alloc_tp_firmware_data(0x100000)) {
		pr_err("tpd:  alloc tp firmware data fail");
		return -ENOMEM;
	}
	if (dev->cb_test_cmd_store)
		dev->cb_test_cmd_store(dev);
	tpd_reset_fw_data_pos_and_size();
	return count;
}
