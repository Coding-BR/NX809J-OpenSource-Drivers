// SPDX-License-Identifier: GPL-2.0-only
#ifndef NUBIA_HW_VERSION_ABI_H
#define NUBIA_HW_VERSION_ABI_H

struct hw_rf_band_gpio_map_str {
	int gpio_A, gpio_B;
	char rf_band[12];
};

#endif
