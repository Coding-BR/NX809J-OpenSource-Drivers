// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_set_dynamic_config(struct tcm_dev *tcm, u8 config_id,
				u16 value, unsigned int delay_ms)
{
	u8 payload[3];
	int result;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_set_dynamic_config");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Device is not in application fw mode, mode: %x\n",
		       "syna_tcm_set_dynamic_config", tcm->firmware_mode);
		return -241;
	}
	if (!delay_ms && !(tcm->transport->flags & 1)) {
		delay_ms = tcm->command_delay_ms;
		printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
		       "syna_tcm_set_dynamic_config");
	}
	payload[0] = config_id;
	payload[1] = value & 0xff;
	payload[2] = value >> 8;
	result = tcm->write_message(tcm, 36, payload, sizeof(payload), NULL, delay_ms);
	if (result < 0) {
		printk("\0013[error] %s: Fail to send command 0x%02x to set %d to field 0x%x\n",
		       "syna_tcm_set_dynamic_config", 36, value, config_id);
		return result;
	}
	return 0;
}
