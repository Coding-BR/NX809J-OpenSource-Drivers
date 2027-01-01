// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int set_gpio_mode(u8 mode)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;

	if (!dev->slot_gpio_mode)
		return -EIO;
	return dev->slot_gpio_mode(dev, mode);
}
