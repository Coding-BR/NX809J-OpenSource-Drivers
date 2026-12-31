// SPDX-License-Identifier: GPL-2.0-only
#include "syna_tcm_release_impl.h"

void syna_tcm_remove_device(struct tcm_dev *tcm)
{
	struct device *device;

	if (!tcm) {
		printk("\0013[error ] %s: Invalid handle\n", "syna_tcm_remove_device");
		return;
	}
	syna_tcm_release_buffers(tcm);
	tcm->owner = NULL;
	tcm->transport = NULL;
	device = syna_request_managed_device();
	if (device)
		devm_kfree(device, tcm);
	else
		printk("\0013[error ] %s: Invalid managed device\n", "syna_pal_mem_free");
	printk("\0016[info ] %s: exit\n", "syna_tcm_remove_device");
}
