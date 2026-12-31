// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

int syna_tcm_v1_parse_idinfo(struct tcm_dev *tcm, const void *data,
			     unsigned int capacity, unsigned int length)
{
	unsigned int size;
	u32 build_id;

	if (!data || !length) {
		printk("\0013[error] %s: Invalid given data buffer\n", "syna_tcm_v1_parse_idinfo");
		return -241;
	}
	size = min(length, 48U);
	if (size > capacity) {
		printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
		       "syna_pal_mem_cpy", capacity, 48, size);
		printk("\0013[error] %s: Fail to copy identification info\n", "syna_tcm_v1_parse_idinfo");
		return -22;
	}
	memcpy(&tcm->identification_info, data, size);
	build_id = get_unaligned_le32(tcm->identification_info.build_id);
	if (tcm->build_id != build_id)
		tcm->build_id = build_id;
	tcm->firmware_mode = tcm->identification_info.mode;
	return 0;
}
