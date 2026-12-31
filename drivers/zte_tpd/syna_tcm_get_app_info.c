// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include <linux/unaligned.h>

int syna_tcm_get_app_info(struct tcm_dev *tcm,
			  struct tcm_application_info *app_info,
			  unsigned int timeout_ms)
{
	struct tcm_buffer *response;
	struct tcm_application_info *app;
	unsigned int length, status;
	int ret;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_get_app_info");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Device is not in application fw mode, mode: %x\n",
		       "syna_tcm_get_app_info", tcm->firmware_mode);
		return -241;
	}
	if (!timeout_ms && !(tcm->transport->flags & 1)) {
		timeout_ms = tcm->command_delay_ms;
		printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
		       "syna_tcm_get_app_info");
	}
	ret = tcm->write_message(tcm, 0x20, NULL, 0, NULL, timeout_ms);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to send command 0x%02x\n",
		       "syna_tcm_get_app_info", 0x20);
		return ret;
	}
	response = &tcm->response;
	app = &tcm->application_info;
	length = min_t(unsigned int, response->data_length, sizeof(*app));
	if (response->lock_depth)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_lock", response->lock_depth);
	mutex_lock((struct mutex *)response->mutex);
	++response->lock_depth;
	if (!response->data)
		goto copy_error;
	if (length > response->buf_size) {
		printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
		       "syna_pal_mem_cpy", response->buf_size, (unsigned int)sizeof(*app), length);
		goto copy_error;
	}
	memcpy(app, response->data, length);
	if (response->lock_depth != 1)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", response->lock_depth);
	--response->lock_depth;
	mutex_unlock((struct mutex *)response->mutex);
	if (app_info)
		memcpy(app_info, app, length);
	status = get_unaligned_le16(app->status);
	if (!status) {
		tcm->max_x = get_unaligned_le16(app->max_x);
		tcm->max_y = get_unaligned_le16(app->max_y);
		tcm->max_objects = get_unaligned_le16(app->max_objects);
		tcm->num_of_image_rows = get_unaligned_le16(app->num_of_image_rows);
		tcm->num_of_image_cols = get_unaligned_le16(app->num_of_image_cols);
		memcpy(tcm->customer_config_id, app->customer_config_id, sizeof(tcm->customer_config_id));
		return 0;
	}
	if (status == 0xff)
		printk("\0013[error] %s: Bad application firmware, status: 0x%x\n",
		       "syna_tcm_get_app_info", status);
	else
		printk("\0013[error] %s: Incorrect application status, 0x%x\n",
		       "syna_tcm_get_app_info", status);
	return -242;

copy_error:
	printk("\0013[error] %s: Fail to copy application info\n", "syna_tcm_get_app_info");
	if (response->lock_depth != 1)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", response->lock_depth);
	--response->lock_depth;
	mutex_unlock((struct mutex *)response->mutex);
	return -22;
}
