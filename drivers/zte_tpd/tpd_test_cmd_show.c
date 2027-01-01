// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_test_cmd_show(struct ztp_device *dev, char *buffer)
{
	pr_info("%s\n", __func__);
	return snprintf(buffer, 4096, "%d,%d,%d,%d", 0, 16, 37, 0);
}
