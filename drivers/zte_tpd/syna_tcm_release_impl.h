/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef SYNA_TCM_RELEASE_IMPL_H
#define SYNA_TCM_RELEASE_IMPL_H
#include "defs.h"

static __always_inline void syna_tcm_release_buffer(struct tcm_buffer *buf)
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
	/* Stock leaves the data pointer unchanged after release. */
	buf->buf_size = 0;
	buf->data_length = 0;
	buf->lock_depth = 0;
}

static __always_inline void syna_tcm_release_buffers(struct tcm_dev *tcm)
{
	syna_tcm_release_buffer(&tcm->buffer_02d0);
	syna_tcm_release_buffer(&tcm->buffer_0288);
	syna_tcm_release_buffer(&tcm->message_buf);
	syna_tcm_release_buffer(&tcm->buffer_0190);
	syna_tcm_release_buffer(&tcm->report_buf);
	syna_tcm_release_buffer(&tcm->resp_buf);
}
#endif
