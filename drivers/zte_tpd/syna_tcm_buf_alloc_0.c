// SPDX-License-Identifier: GPL-2.0-only
#include "syna_tcm_buf_alloc_impl.h"

/* The stock copy used by the configuration-ID test requests 16 bytes. */
int syna_tcm_buf_alloc_0(struct tcm_buffer *buf)
{
	return syna_tcm_buf_alloc_impl(buf, 16);
}
