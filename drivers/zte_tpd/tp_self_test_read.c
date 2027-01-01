// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_self_test_read(struct file *file, char __user *buffer, size_t count,
			 loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char *data;
	int length = 0;

	if (*pos)
		return 0;
	data = kzalloc(4096, GFP_KERNEL);
	if (!data) {
		pr_err("tpd: alloc data_buf failed");
		return -ENOMEM;
	}
	/* Release the allocation if the shared offset changed while allocating. */
	if (*pos) {
		kfree(data);
		return 0;
	}
	if (dev->cb_test_cmd_show)
		length = dev->cb_test_cmd_show(dev, data);
	simple_read_from_buffer(buffer, count, pos, data, length);
	kfree(data);
	tp_free_tp_firmware_data();
	return length;
}
