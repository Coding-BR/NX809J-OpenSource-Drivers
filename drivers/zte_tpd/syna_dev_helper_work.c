// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

void syna_dev_helper_work(struct work_struct *work)
{
	struct syna_tcm *tcm = container_of(work, struct syna_tcm, helper_work);
	struct tcm_dev *dev;
	u16 status;

	if ((u8)tcm->helper_pending != 1)
		goto done;
	dev = tcm->tcm_dev;
	if (dev->firmware_mode == 0x0b) {
		if (syna_tcm_get_boot_info(dev, NULL, 20) >= 0)
			printk("\0016[info ] %s: Bootloader status: 0x%x (reset reason: 0x%x)\n",
			       "syna_dev_helper_work", dev->boot_info.reserved_01[0],
			       dev->boot_info.reserved_09[0]);
		dev = tcm->tcm_dev;
		if (dev->firmware_mode == 0x0b) {
			queue_delayed_work_on(32, tcm->reflash_work.wq, (struct delayed_work *)&tcm->reflash_work, 25);
			dev = tcm->tcm_dev;
		}
	}
	if (dev->firmware_mode == 1) {
		status = get_unaligned_le16(dev->application_info.status);
		if (status) {
			printk("\0016[info ] %s: Bad app status: 0x%x\n", "syna_dev_helper_work", status);
			if (tcm->tcm_dev->firmware_mode == 0x0b)
				queue_delayed_work_on(32, tcm->reflash_work.wq, (struct delayed_work *)&tcm->reflash_work, 25);
		} else {
			printk("\0016[info ] %s: Re-configure the app fw due to reset\n",
			       "syna_dev_helper_work");
			tcm->set_up_app_fw(tcm);
		}
	}
done:
	tcm->helper_pending = 0;
}
