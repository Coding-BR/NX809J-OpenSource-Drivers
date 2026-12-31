// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_pal_mem_free(void *ptr)
{
	struct device *dev = syna_request_managed_device();

	if (!dev) {
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_free");
		return;
	}
	if (ptr)
		devm_kfree(dev, ptr);
}
