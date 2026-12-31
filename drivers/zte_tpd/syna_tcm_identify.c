// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_identify(struct tcm_dev *tcm,
		       struct tcm_identification_info *identify_info,
		       unsigned int timeout_ms)
{
	struct tcm_buffer *response;
	unsigned int length;
	int ret;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n", "syna_tcm_identify");
		return -241;
	}
	if (!timeout_ms && !(tcm->transport->flags & 1)) {
		timeout_ms = tcm->command_delay_ms;
		printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
		       "syna_tcm_identify");
	}
	ret = tcm->write_message(tcm, 0x02, NULL, 0, NULL, timeout_ms);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to send command 0x%02x\n", "syna_tcm_identify", 0x02);
		return ret;
	}
	tcm->firmware_mode = tcm->identification_info.mode;
	printk("\0016[info ] %s: TCM Fw mode: 0x%02x, TCM ver.: %d\n",
	       "syna_tcm_identify", tcm->identification_info.mode, tcm->identification_info.version);
	if (!identify_info)
		return ret;
	response = &tcm->response;
	if (response->lock_depth)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_lock", response->lock_depth);
	mutex_lock((struct mutex *)response->mutex);
	++response->lock_depth;
	length = min_t(unsigned int, response->data_length, sizeof(*identify_info));
	if (!response->data)
		goto copy_error;
	if (length > response->buf_size) {
		printk("\0013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
		       "syna_pal_mem_cpy", response->buf_size, (unsigned int)sizeof(*identify_info), length);
		goto copy_error;
	}
	memcpy(identify_info, response->data, length);
	if (response->lock_depth != 1)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", response->lock_depth);
	--response->lock_depth;
	mutex_unlock((struct mutex *)response->mutex);
	return 0;

copy_error:
	printk("\0013[error] %s: Fail to copy identify info to caller\n", "syna_tcm_identify");
	syna_tcm_buf_unlock(response);
	return -22;
}
