// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_charger_mode(struct syna_tcm *tcm, int value, unsigned int delay_ms)
{
	int ret;

	printk("\0016[info ] %s: enter,state is %d\n",
	       "syna_dev_set_charger_mode", value);
	if (!tcm)
		return -EINVAL;
	ret = syna_tcm_set_dynamic_config(tcm->tcm_dev, 7, value, delay_ms);
	return ret < 0 ? ret : 0;
}
