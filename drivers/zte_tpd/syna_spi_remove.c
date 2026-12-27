// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern void syna_spi_release_resources(struct syna_hw_interface *hw);
extern void syna_spi_free_mem(void);

void syna_spi_remove(struct spi_device *spi)
{
	struct syna_hw_interface *hw = &syna_spi_hw_if;

	if (hw->spi != spi)
		return;
	syna_spi_free_mem();
	syna_spi_release_resources(hw);
	hw->spi = NULL;
	syna_spi_device.dev.platform_data = NULL;
	syna_spi_device.dev.parent = NULL;
}
