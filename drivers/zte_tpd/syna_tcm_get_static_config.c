// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_get_static_config(struct tcm_dev *tcm, char *config,
			       unsigned int length, unsigned int delay_ms)
{
	struct tcm_buffer *response;
	u16 required;
	int result;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_get_static_config");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Device is not in application fw mode, mode: %x\n",
		       "syna_tcm_get_static_config", tcm->firmware_mode);
		return -241;
	}
	if (!delay_ms) {
		if (tcm->transport->flags & 1) {
			delay_ms = 0;
		} else {
			delay_ms = tcm->command_delay_ms;
			printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
			       "syna_tcm_get_static_config");
		}
	}
	required = tcm->application_info.static_config_size[0] |
		   (tcm->application_info.static_config_size[1] << 8);
	if (required > length) {
		printk("\0013[error] %s: Invalid buffer input, given size: %d (actual: %d)\n",
		       "syna_tcm_get_static_config", length, required);
		return -241;
	}
	result = tcm->write_message(tcm, 33, NULL, 0, NULL, delay_ms);
	if (result < 0) {
		printk("\0013[error] %s: Fail to send command 0x%02x\n",
		       "syna_tcm_get_static_config", 33);
		return result;
	}
	response = &tcm->response;
	if (!config || response->data_length > length)
		return result;

	syna_tcm_buf_lock(response);
	if (response->data) {
		if (response->data_length <= length &&
		    response->data_length <= response->buf_size) {
			memcpy(config, response->data, response->data_length);
			syna_tcm_buf_unlock(response);
			return 0;
		}
		printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
		       "syna_pal_mem_cpy", response->buf_size, length,
		       response->data_length);
	}
	printk("\0013[error] %s: Fail to copy static config data to caller\n",
	       "syna_tcm_get_static_config");
	syna_tcm_buf_unlock_0(response);
	return -EINVAL;
}
