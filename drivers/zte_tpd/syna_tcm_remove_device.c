// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* Match the stock release order and its buffer bookkeeping. */
static __always_inline void release_buffer(struct tcm_buffer *buf)
{
	struct device *device;

	if (buf->lock_depth)
		printk("\0013[error ] %s: Buffer still in used, %d references\n",
		       "syna_tcm_buf_release", buf->lock_depth);
	device = syna_request_managed_device();
	if (device) {
		if (buf->data)
			devm_kfree(device, buf->data);
	} else {
		printk("\0013[error ] %s: Invalid managed device\n",
		       "syna_pal_mem_free");
	}
	/* The stock routine clears size, length and depth, leaving data unchanged. */
	buf->buf_size = 0;
	buf->data_length = 0;
	buf->lock_depth = 0;
}

void syna_tcm_remove_device(struct tcm_dev *tcm)
{
	struct device *device;

	if (!tcm) {
		printk("\0013[error ] %s: Invalid handle\n", "syna_tcm_remove_device");
		return;
	}
	release_buffer(&tcm->buffer_02d0);
	release_buffer(&tcm->buffer_0288);
	release_buffer(&tcm->message_buf);
	release_buffer(&tcm->buffer_0190);
	release_buffer(&tcm->report_buf);
	release_buffer(&tcm->resp_buf);
	tcm->owner = NULL;
	tcm->transport = NULL;
	device = syna_request_managed_device();
	if (device)
		devm_kfree(device, tcm);
	else
		printk("\0013[error ] %s: Invalid managed device\n", "syna_pal_mem_free");
	printk("\0016[info ] %s: exit\n", "syna_tcm_remove_device");
}
