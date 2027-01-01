// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_goodix_ts_resume(void *context)
{
	struct syna_tcm *tcm = context;

	return syna_dev_resume(&tcm->pdev->dev);
}
