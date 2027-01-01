// SPDX-License-Identifier: GPL-2.0-only
#include <linux/fs.h>
#include "defs.h"

int syna_release(struct inode *inode, struct file *file)
{
	printk(unk_3A388, "syna_release", 0);
	return 0;
}
