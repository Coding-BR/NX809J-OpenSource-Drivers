// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_get_dynamic_config(struct tcm_dev *tcm, u8 config_id,
				u16 *value, unsigned int delay_ms)
{
	int result;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_get_dynamic_config");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Device is not in application fw mode, mode: %x\n",
		       "syna_tcm_get_dynamic_config", tcm->firmware_mode);
		return -241;
	}
	if (!delay_ms && !(tcm->transport->flags & 1)) {
		delay_ms = tcm->command_delay_ms;
		printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
		       "syna_tcm_get_dynamic_config");
	}
	result = tcm->write_message(tcm, 35, &config_id, 1, NULL, delay_ms);
	if (result < 0) {
		printk("\0013[error] %s: Fail to send command 0x%02x to get dynamic field 0x%x\n",
		       "syna_tcm_get_dynamic_config", 35, config_id);
		return result;
	}
	if (tcm->response.data_length < 2) {
		printk("\0013[error] %s: Invalid resp data size, %d\n",
		       "syna_tcm_get_dynamic_config", tcm->response.data_length);
		return result;
	}
	*value = tcm->response.data[0] | ((u16)tcm->response.data[1] << 8);
	return 0;
}
