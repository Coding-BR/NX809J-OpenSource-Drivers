// SPDX-License-Identifier: GPL-2.0-only
#ifndef SYNA_TCM_BUF_UNLOCK_IMPL_H
#define SYNA_TCM_BUF_UNLOCK_IMPL_H

#include "defs.h"

static __always_inline void syna_tcm_buf_unlock_impl(struct tcm_buffer *buf)
{
	if (buf->lock_depth == 1) {
		buf->lock_depth = 0;
	} else {
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", buf->lock_depth);
		buf->lock_depth--;
	}
	mutex_unlock((struct mutex *)buf->mutex);
}

#endif
