// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_v1_set_up_max_rw_size(struct tcm_dev *tcm, u32 read_size, u32 write_size)
{
	u32 limit;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n", "syna_tcm_v1_set_up_max_rw_size");
		return -241;
	}
	if (tcm->protocol_version != 1) {
		printk("\0013[error] %s: Invalid identify report stored\n", "syna_tcm_v1_set_up_max_rw_size");
		return -241;
	}
	limit = tcm->identify_max_write_size;
	if (limit >= read_size) {
		if (tcm->host_max_write_size)
			limit = min(limit, tcm->host_max_write_size);
		limit = min(limit, read_size);
		if (tcm->max_write_size != limit)
			tcm->max_write_size = limit;
	}
	if (tcm->host_max_write_size)
		write_size = min(write_size, tcm->host_max_read_size);
	if (tcm->max_read_size != write_size)
		tcm->max_read_size = write_size;
	return 0;
}
