// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_BBAT_test_write(struct file *file, const char __user *buffer, size_t count,
			loff_t *pos)
{
	pr_info("tpd: reserved no use");
	return count;
}
