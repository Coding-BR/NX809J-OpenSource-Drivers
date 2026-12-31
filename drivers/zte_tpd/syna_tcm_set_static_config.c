// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_set_static_config(struct tcm_dev *tcm, char *config,
			       unsigned int length, unsigned int delay_ms)
{
	u16 required;
	int result;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_set_static_config");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Device is not in application fw mode, mode: %x\n",
		       "syna_tcm_set_static_config", tcm->firmware_mode);
		return -241;
	}
	if (!delay_ms && !(tcm->transport->flags & 1)) {
		delay_ms = tcm->command_delay_ms;
		printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
		       "syna_tcm_set_static_config");
	}
	required = tcm->application_info.static_config_size[0] |
		   (tcm->application_info.static_config_size[1] << 8);
	if (required != length) {
		printk("\0013[error] %s: Invalid static config size, given: %d (actual: %d)\n",
		       "syna_tcm_set_static_config", length, required);
		return -241;
	}
	result = tcm->write_message(tcm, 34, (u8 *)config, length, NULL, delay_ms);
	if (result < 0) {
		printk("\0013[error] %s: Fail to send command 0x%02x\n",
		       "syna_tcm_set_static_config", 34);
		return result;
	}
	return 0;
}
