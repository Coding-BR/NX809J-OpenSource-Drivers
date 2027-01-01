// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void tp_ghost_check_work(struct work_struct *work)
{
	struct ztp_device *dev = (void *)(unsigned long)tpd_cdev;
	int count;

	(void)work;
	if (tp_ghost_check()) {
		printk(KERN_NOTICE "tpd: may be ghost point");
		count = dev->ghost_reset_count;
		if (count > 2) {
			printk(KERN_NOTICE "tpd: ghost_rst_num has already exceeded 3 times, skip");
		} else {
			if (dev->cb_syna_ghost_check_reset) {
				dev->cb_syna_ghost_check_reset(dev);
				printk(KERN_NOTICE "tpd: ghost check reset, ghost_rst_num = %d",
				       dev->ghost_reset_count + 1);
			}
			dev->ghost_reset_count = dev->ghost_reset_count + 1;
		}
	}
	ghost_check_reset();
	dev->ghost_work_pending = 0;
}
