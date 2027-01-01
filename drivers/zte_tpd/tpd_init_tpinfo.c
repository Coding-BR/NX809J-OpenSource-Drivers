// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

/* Fields observed in the controller identification record. */
struct ztp_identification {
	u8 reserved_0000[12];
	u32 firmware_version;
	u8 reserved_0010[198 - 16];
	__be16 config_version;
};

static_assert(offsetof(struct ztp_identification, config_version) == 198);

int tpd_init_tpinfo(struct ztp_device *dev)
{
	struct ztp_identification *info = (void *)dev->syna->tcm_dev;

	pr_info("%s\n", __func__);
	dev->ic_type = 1;
	memcpy(dev->chip_name, "synaptics_3910V", sizeof("synaptics_3910V"));
	dev->spi_number = 4;
	dev->firmware_version = info->firmware_version;
	dev->config_version = get_unaligned_be16(&info->config_version);
	return 0;
}
