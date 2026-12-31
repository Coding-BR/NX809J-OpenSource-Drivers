// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_buf_lock(struct tcm_buffer *buf)
{
	if (buf->lock_depth)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_lock", buf->lock_depth);
	mutex_lock((struct mutex *)buf->mutex);
	buf->lock_depth++;
	return 0;
}
