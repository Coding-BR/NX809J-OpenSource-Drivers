// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_play_game(struct syna_tcm *tcm, int value,
			   unsigned int delay_ms)
{
	u32 bits = (u32)value;
	int result;

	printk("\0016[info ] %s: enter,state is %d\n",
	       "syna_dev_set_play_game", value);
	if (!tcm)
		return -22;
	result = syna_tcm_set_dynamic_config(tcm->tcm_dev, 213,
					    bits | (bits << 1), delay_ms);
	return result < 0 ? result : 0;
}
