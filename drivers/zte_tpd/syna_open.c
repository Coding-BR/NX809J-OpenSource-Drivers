// SPDX-License-Identifier: GPL-2.0-only
#include <linux/fs.h>
#include "defs.h"

static_assert(offsetof(struct file, private_data) == 0x20);

int syna_open(struct inode *inode, struct file *file)
{
	struct miscdevice *misc = file->private_data;

	file->private_data = container_of(misc, struct syna_tcm, misc);
	printk(unk_3BF68, "syna_open", 0);
	return 0;
}
