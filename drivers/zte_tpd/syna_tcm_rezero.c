// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_rezero(struct tcm_dev *tcm, unsigned int delay_ms)
{
	int ret;

	if (!tcm || tcm->firmware_mode != 1) {
		printk(tcm ? unk_33E1E : unk_3365A, "syna_tcm_rezero");
		return -241;
	}

	if (!delay_ms && !(tcm->transport->flags & 1)) {
		printk(unk_3BA3F, "syna_tcm_rezero");
		delay_ms = tcm->command_delay_ms;
	}

	ret = tcm->write_message(tcm, 39, NULL, 0, NULL, delay_ms);
	if (ret < 0) {
		printk(unk_39AB7, "syna_tcm_rezero", 39);
		return ret;
	}
	return 0;
}
