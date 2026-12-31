// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_sensibility_level(struct syna_tcm *tcm, int value,
	  unsigned int delay_ms)
{
	static const char messages[][72] = {
		"\0016[info ] %s: %s success in sensibility_level_0",
		"\0016[info ] %s: %s success in sensibility_level_1",
		"\0016[info ] %s: %s success in sensibility_level_2",
		"\0016[info ] %s: %s success in sensibility_level_3",
		"\0016[info ] %s: %s success in sensibility_level_4",
	};
	int result;

	printk("\0016[info ] %s: %s: enter\n", "syna_dev_set_sensibility_level", "syna_dev_set_sensibility_level");
	if (!tcm)
		return -22;
	if ((unsigned int)value > 4) {
		printk("\0013[error] %s: %s: enable not support", "syna_dev_set_sensibility_level", "syna_dev_set_sensibility_level");
		return 0;
	}
	result = syna_tcm_set_dynamic_config(tcm->tcm_dev, 249,
					    (tcm->touch_level_middle << 4) | (tcm->touch_level_high << 8) | (u32)value, delay_ms);
	if (result < 0)
		return result;
	printk(messages[value], "syna_dev_set_sensibility_level", "syna_dev_set_sensibility_level");
	return 0;
}
