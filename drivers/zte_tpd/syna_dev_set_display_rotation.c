// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_display_rotation(struct syna_tcm *tcm, int value,
				   unsigned int delay_ms)
{
	u32 rotation = READ_ONCE(tcm->display_rotation);
	u32 grip = rotation ? 3 : 0;
	int result;

	printk("\0016[info ] %s: set display_rotation state %d\n",
	       "syna_dev_set_display_rotation", value);
	if (!tcm)
		return -22;
	result = syna_tcm_set_dynamic_config(tcm->tcm_dev, 182, grip, delay_ms);
	if (result < 0)
		return result;
	printk("\0016[info ] %s: success set edge suppression, enable_grip is %d",
	       "syna_dev_set_display_rotation", grip);
	result = syna_tcm_set_dynamic_config(tcm->tcm_dev, 181, rotation, delay_ms);
	if (result < 0)
		return result;
	printk("\0016[info ] %s: success set game suppression level is %d",
	       "syna_dev_set_display_rotation", rotation);
	result = syna_tcm_set_dynamic_config(tcm->tcm_dev, 180, value, delay_ms);
	if (result < 0)
		return result;
	printk("\0016[info ] %s: success set mrotation is %d",
	       "syna_dev_set_display_rotation", value);
	return 0;
}
