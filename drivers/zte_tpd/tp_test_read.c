// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_test_read(struct file *file, char __user *buffer, size_t count,
		     loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[10] = { 0 };
	int status, length;

	if (*pos)
		return 0;
	if ((u8)dev->probe_fail_chip_id == 0xff)
		status = (dev->syna_probe_flag_001d & 1) ? 0 : 2;
	else
		status = 1;
	pr_info("tpd: probe chip id 0x%02x, status %d\n",
		(u8)dev->probe_fail_chip_id, status);
	length = snprintf(text, sizeof(text), "%d\n", status);
	return simple_read_from_buffer(buffer, count, pos, text, length);
}
