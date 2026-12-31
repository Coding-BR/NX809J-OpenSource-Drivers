// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void *syna_pal_mem_alloc(int size)
{
	struct device *dev = syna_request_managed_device();

	if (!dev) {
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_alloc");
		return NULL;
	}
	if (size <= 0) {
		printk("\0013[error] %s: Invalid parameter\n", "syna_pal_mem_alloc");
		return NULL;
	}
	return devm_kmalloc(dev, size, 3520);
}
