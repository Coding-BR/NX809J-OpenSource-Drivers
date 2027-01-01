// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include "zte_tpd_cfi.h"

/* The controller supplies this callback. Its stock CFI tag is retained while
 * the provider's source-level prototype remains unconfirmed. */
typedef void (*suspend_command_fn)(struct ztp_device *, unsigned long);

__nocfi ssize_t suspend_store(struct file *file, const char __user *buffer,
                               size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	suspend_command_fn callback;
	unsigned int value;

	if (kstrtouint_from_user(buffer, count, 10, &value))
		return -EINVAL;
	value = !!value;
	pr_info("%s: %u\n", __func__, value);
	mutex_lock(&dev->cmd_mutex);
	if (value == dev->suspend_request_value) {
		pr_info("%s: unchanged\n", __func__);
	} else {
		callback = (suspend_command_fn)dev->slot_suspend_write;
		dev->suspend_request_value = value;
		if (callback) {
			if (*(u32 *)((char *)callback - sizeof(u32)) != 953529488)
				zte_tpd_cfi_fail_x8(callback, 953529488);
			callback(dev, 0);
		}
	}
	mutex_unlock(&dev->cmd_mutex);
	return count;
}
