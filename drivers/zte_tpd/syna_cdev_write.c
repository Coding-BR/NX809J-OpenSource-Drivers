// SPDX-License-Identifier: GPL-2.0-only
#include <linux/fs.h>
#include "syna_cdev_state.h"

ssize_t syna_cdev_write(struct file *file, const char __user *buffer, size_t count, loff_t *offset)
{
	struct syna_cdev_state_view *state;
	s32 result;

	if (!count)
		return 0;
	state = syna_cdev_state();
	if (!state)
		return -ENODEV;
	mutex_lock((struct mutex *)&qword_316A0);
	result = syna_cdev_ioctl_raw_write((long)state, (unsigned long)buffer,
					   (u32)count, (u32)count);
	if ((size_t)(ssize_t)result != count)
		printk("\0013[error] %s: Write failed, count %u\n", "syna_cdev_write", (u32)count);
	mutex_unlock((struct mutex *)&qword_316A0);
	return result;
}
