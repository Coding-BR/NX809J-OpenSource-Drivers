// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_dev_shutdown(struct platform_device *pdev)
{
	syna_dev_remove(pdev);
}
