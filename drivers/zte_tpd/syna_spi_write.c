// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_spi_transfer(struct tcm_hw_platform *, u8 *, unsigned int, bool);

int syna_spi_write(struct tcm_hw_platform *platform, u8 *data, unsigned int length)
{
	return syna_spi_transfer(platform, data, length, false);
}
