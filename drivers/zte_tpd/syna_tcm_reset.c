// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_reset(struct tcm_dev *tcm, unsigned int delay_ms)
{
	unsigned int wait_ms = 0;
	int ret;

	if (!tcm || !tcm->transport)
		return -241;

	if (delay_ms) {
		wait_ms = max(delay_ms, tcm->timing_01ec);
	} else if (!(tcm->transport->flags & 1)) {
		printk(unk_3BA3F, "syna_tcm_reset");
		wait_ms = tcm->timing_01ec;
	}

	ret = tcm->write_message(tcm, 4, NULL, 0, NULL, wait_ms);
	if (ret < 0) {
		printk(unk_39AB7, "syna_tcm_reset", 4);
		return ret;
	}

	tcm->firmware_mode = tcm->identification_info.mode;
	if (tcm->check_max_rw_size)
		tcm->check_max_rw_size(tcm);

	if (!tcm->post_reset_callback)
		return 0;

	ret = tcm->post_reset_callback(tcm->post_reset_context);
	if (ret < 0) {
		printk(unk_32B5F, "syna_tcm_reset");
		return ret;
	}

	return 0;
}
