// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void tpd_reset_gpio_output(u8 value)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	if (dev->slot_reset_gpio)
		dev->slot_reset_gpio(value & 1);
}
