// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include <linux/unaligned.h>

static __always_inline void save_result(struct tcm_buffer *buffer,
					const u8 *source, unsigned int length)
{
	if (!buffer || syna_tcm_buf_alloc(buffer, length) < 0)
		return;
	if (buffer->data) {
		if (buffer->buf_size < length)
			printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
			       "syna_pal_mem_cpy", length, buffer->buf_size, length);
		else
			memcpy(buffer->data, source, length);
	}
	buffer->data_length = length;
}

int syna_tcm_testing_build_id(struct tcm_dev *tcm, struct testing_item *item,
			      bool dual_firmware)
{
	struct tcm_identification_info info = {};
	u32 build_id;
	bool matched = true;
	int ret;

	if (!tcm || !item)
		return -161;
	ret = syna_tcm_identify(tcm, &info, 0);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to get identification\n",
		       "syna_tcm_testing_build_id");
		item->result = false;
		ret = -163;
		goto report;
	}
	build_id = get_unaligned_le32(info.build_id);
	save_result(item->result_data, info.build_id, 4);
	save_result(item->result_aux, info.part_number, 16);
	if (dual_firmware) {
		item->result = true;
		goto report;
	}
	if (item->limit_primary && item->limit_primary->size >= 4) {
		u32 expected = get_unaligned_le32(item->limit_primary->data);

		if (expected != build_id) {
			printk("\0013[error] %s: Firmware ID mismatched, FW: %d (limit: %d)\n",
			       "syna_tcm_testing_0001_check_build_id",
			       (s32)build_id, (s32)expected);
			matched = false;
		}
	}
	if (item->limit_secondary && item->limit_secondary->size)
		matched &= syna_tcm_testing_0001_check_device_id(
			(const char *)info.part_number, item->limit_secondary->data,
			item->limit_secondary->size);
	item->result = matched;
	if (!matched)
		ret = -162;
report:
	printk("\0016[info ] %s: Result = %s\n",
	       "syna_tcm_testing_build_id", item->result ? "pass" : "fail");
	return ret;
}
