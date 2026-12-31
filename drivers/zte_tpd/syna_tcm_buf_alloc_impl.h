// SPDX-License-Identifier: GPL-2.0-only
#ifndef SYNA_TCM_BUF_ALLOC_IMPL_H
#define SYNA_TCM_BUF_ALLOC_IMPL_H

#include "defs.h"

/* Clear the entire capacity even when the existing allocation is reused. */
static __always_inline int syna_tcm_buf_alloc_impl(struct tcm_buffer *buf,
						   unsigned int size)
{
	struct device *device;
	u32 capacity = buf->buf_size;

	if (capacity < size) {
		if (buf->data) {
			device = syna_request_managed_device();
			if (device)
				devm_kfree(device, buf->data);
			else
				printk("\0013[error] %s: Invalid managed device\n",
				       "syna_pal_mem_free");
		}
		device = syna_request_managed_device();
		if (!device) {
			printk("\0013[error] %s: Invalid managed device\n",
			       "syna_pal_mem_alloc");
			buf->data = NULL;
		} else {
			buf->data = devm_kmalloc(device, size, GFP_KERNEL | __GFP_ZERO);
		}
		if (!buf->data) {
			printk("\0013[error] %s: Fail to allocate memory (size = %d)\n",
			       "syna_tcm_buf_alloc", size);
			buf->buf_size = 0;
			buf->data_length = 0;
			return -243;
		}
		capacity = size;
		buf->buf_size = size;
	}
	memset(buf->data, 0, capacity);
	buf->data_length = 0;
	return 0;
}

#endif
