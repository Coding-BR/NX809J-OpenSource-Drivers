// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

#ifndef SYNA_TCM_BUF_COPY_STORAGE
#define SYNA_TCM_BUF_COPY_STORAGE
#endif

/* The included copies use the same buffer layout and lock order. */
SYNA_TCM_BUF_COPY_STORAGE int syna_tcm_buf_copy_2(struct tcm_buffer *dst,
					       struct tcm_buffer *src)
{
	struct device *device;
	u32 size;
	int result = 0;

	if (dst->lock_depth)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_lock", dst->lock_depth);
	mutex_lock((struct mutex *)dst->mutex);
	dst->lock_depth++;
	if (src->lock_depth)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_lock", src->lock_depth);
	mutex_lock((struct mutex *)src->mutex);
	src->lock_depth++;

	if (dst->buf_size < src->data_length) {
		/* The original performs this addition in 32 bits. */
		size = src->data_length + 1;
		if (dst->buf_size >= size) {
			size = dst->buf_size;
		} else {
			if (dst->data) {
				device = syna_request_managed_device();
				if (device)
					devm_kfree(device, dst->data);
				else
					printk("\0013[error] %s: Invalid managed device\n",
					       "syna_pal_mem_free");
			}
			device = syna_request_managed_device();
			dst->data = NULL;
			if (!device)
				printk("\0013[error] %s: Invalid managed device\n",
				       "syna_pal_mem_alloc");
			else if (src->data_length >= 0x7fffffffU)
				printk("\0013[error] %s: Invalid parameter\n",
				       "syna_pal_mem_alloc");
			else {
				dst->data = devm_kmalloc(device, size,
							 GFP_KERNEL | __GFP_ZERO);
			}
			if (!dst->data) {
				printk("\0013[error] %s: Fail to allocate memory (size = %d)\n",
				       "syna_tcm_buf_alloc", size);
				dst->buf_size = 0;
				dst->data_length = 0;
				printk("\0013[error] %s: Fail to reallocate the given buffer, size: %d\n",
				       "syna_tcm_buf_copy", size);
				result = -243;
				goto unlock;
			}
			dst->buf_size = size;
		}
		memset(dst->data, 0, size);
		dst->data_length = 0;
	}

	if (!dst->data || !src->data) {
		result = -EINVAL;
		goto copy_error;
	}
	if (src->data_length > dst->buf_size || src->data_length > src->buf_size) {
		printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
		       "syna_pal_mem_cpy", src->buf_size, dst->buf_size,
		       src->data_length);
		result = -EINVAL;
		goto copy_error;
	}
	memcpy(dst->data, src->data, src->data_length);
	dst->data_length = src->data_length;
	goto unlock;

copy_error:
	printk("\0013[error] %s: Fail to copy data to caller, size: %d\n",
	       "syna_tcm_buf_copy", src->data_length);
unlock:
	if (src->lock_depth != 1)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", src->lock_depth);
	src->lock_depth = src->lock_depth == 1 ? 0 : src->lock_depth - 1;
	mutex_unlock((struct mutex *)src->mutex);
	if (dst->lock_depth != 1)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", dst->lock_depth);
	dst->lock_depth = dst->lock_depth == 1 ? 0 : dst->lock_depth - 1;
	mutex_unlock((struct mutex *)dst->mutex);
	return result;
}
