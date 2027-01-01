// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_process_unexpected_reset(u8 code, const u8 *data,
				      unsigned int length, void *context)
{
	struct syna_tcm *tcm = context;

	(void)code;
	(void)data;
	(void)length;
	if (!tcm) {
		printk(unk_38D56, __func__);
		return -EINVAL;
	}
	if (tcm->power_state != 1)
		return 0;

	printk(unk_32499, __func__);
	if (!tcm->workqueue) {
		printk(unk_3BEBC, __func__);
		return -EINVAL;
	}
	if (!tcm->helper_pending) {
		tcm->helper_pending = 1;
		queue_work(tcm->workqueue, &tcm->helper_work);
	}
	return 0;
}
