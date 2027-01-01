// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_BBAT_test_read(struct file *file, char __user *buffer, size_t count,
			  loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[16] = { 0 };
	int status, length;

	if (*pos)
		return 0;
	if (dev->slot_bbat_read)
		status = dev->slot_bbat_read(dev);
	else
		status = 2 * (dev->reserved_0014 == 0);
	if (dev->slot_bbat_read && status)
		pr_info("tpd: tp bbat test failed\n");
	length = snprintf(text, 10, "%d\n", status);
	return simple_read_from_buffer(buffer, count, pos, text, length);
}
