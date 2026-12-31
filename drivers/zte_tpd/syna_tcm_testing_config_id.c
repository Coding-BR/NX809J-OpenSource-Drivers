// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_testing_config_id(struct tcm_dev *tcm, struct testing_item *item,
			       bool dual_firmware)
{
	struct tcm_application_info app = {};
	struct tcm_buffer *buffer;
	int ret;

	if (!tcm || !item)
		return -161;
	ret = syna_tcm_get_app_info(tcm, &app, 0);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to get application info\n",
		       "syna_tcm_testing_config_id");
		item->result = false;
		ret = -163;
		goto report;
	}
	buffer = item->result_data;
	if (buffer && syna_tcm_buf_alloc_0(buffer) >= 0) {
		if (buffer->data) {
			if (buffer->buf_size < sizeof(app.customer_config_id))
				printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
				       "syna_pal_mem_cpy", 16, 16, buffer->buf_size);
			else
				memcpy(buffer->data, app.customer_config_id, 16);
		}
		buffer->data_length = 16;
	}
	if (dual_firmware) {
		item->result = true;
		printk("\0016[info ] %s: Result = %s\n",
		       "syna_tcm_testing_config_id", "pass");
		return ret;
	}
	if (item->limit_primary && item->limit_primary->size)
		item->result = syna_tcm_testing_0002_check_config_id(
			app.customer_config_id, item->limit_primary->data,
			(int)item->limit_primary->size);
	if (!item->result)
		ret = -162;
report:
	printk("\0016[info ] %s: Result = %s\n",
	       "syna_tcm_testing_config_id", item->result ? "pass" : "fail");
	return ret;
}
