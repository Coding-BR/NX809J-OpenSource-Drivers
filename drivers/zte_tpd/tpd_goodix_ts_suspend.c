// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_goodix_ts_suspend(void *context)
{
	struct syna_tcm *tcm = context;

	return syna_dev_suspend(&tcm->pdev->dev);
}
