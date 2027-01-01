// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void set_lcd_reset_processing(u8 value)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	dev->ignore_tp_irq = value;
	pr_info("tpd: cdev->ignore_tp_irq is %d.\n", value & 1);
}
