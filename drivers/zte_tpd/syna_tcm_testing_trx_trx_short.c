// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern bool syna_tcm_testing_check_array_data(u8 *data, size_t data_size,
					      u8 *limit, size_t limit_size);

int syna_tcm_testing_trx_trx_short(struct tcm_dev *tcm,
				   struct testing_item *item,
				   bool dual_firmware)
{
	struct tcm_buffer buffer = {};
	struct device *dev;
	const char *result_name = "fail";
	int result;

	if (!tcm || !item)
		return -161;

	_mutex_init(buffer.mutex, "(struct mutex *)ptr",
		    &syna_pal_mutex_alloc___key_5);
	result = syna_tcm_run_production_test(tcm, 1, &buffer, 0);
	if (result < 0) {
		printk("\0013[error] %s: Fail to run test PID%d\n",
		       "syna_tcm_testing_trx_trx_short", 1);
		item->result = false;
		result = -163;
	} else {
		if (item->result_data)
			syna_tcm_buf_copy_0(item->result_data, &buffer);

		if (dual_firmware) {
			item->result = true;
		} else if (item->limit_primary) {
			item->result = syna_tcm_testing_check_array_data(
				buffer.data, buffer.data_length,
				(u8 *)item->limit_primary->data,
				item->limit_primary->size);
			if (!item->result)
				result = -162;
		} else {
			item->result = false;
			result = -162;
		}
		if (item->result)
			result_name = "pass";
	}

	printk("\0016[info ] %s: Result = %s\n",
	       "syna_tcm_testing_trx_trx_short", result_name);
	if (buffer.lock_depth)
		printk("\0013[error] %s: Buffer still in used, %d references\n",
		       "syna_tcm_buf_release", buffer.lock_depth);
	dev = syna_request_managed_device();
	if (dev) {
		if (buffer.data)
			devm_kfree(dev, buffer.data);
	} else {
		printk("\0013[error] %s: Invalid managed device\n",
		       "syna_pal_mem_free");
	}
	return result;
}
