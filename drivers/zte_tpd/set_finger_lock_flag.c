// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t set_finger_lock_flag(struct file *file, const char __user *buffer,
                             size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	unsigned int value;

	if (kstrtouint_from_user(buffer, count, 10, &value))
		return -EINVAL;
	value = !!value;
	pr_info("%s: %u\n", __func__, value);
	dev->finger_lock_value = value;
	if (value) {
		if (ufp_tp_ops.field_a0 == 1)
			complete(&ufp_tp_ops.gesture_complete);
		if (!dev->one_key_value) {
			msleep(100);
			report_ufp_uevent(0);
		}
	}
	return count;
}
