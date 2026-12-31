// SPDX-License-Identifier: GPL-2.0-only
#include "syna_tcm_buf_alloc_impl.h"

int syna_tcm_buf_alloc(struct tcm_buffer *buf, unsigned int size)
{
	return syna_tcm_buf_alloc_impl(buf, size);
}
