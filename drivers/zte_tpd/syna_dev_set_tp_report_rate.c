// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_tp_report_rate(struct syna_tcm *tcm, int value,
				unsigned int delay_ms)
{
	static const u8 settings[] = { 0, 5, 4, 3, 1 };
	static const char messages[][48] = {
		"\0016[info ] %s: success in 120Hz",
		"\0016[info ] %s: success in 180Hz",
		"\0016[info ] %s: success in 300Hz",
		"\0016[info ] %s: success in 360Hz",
		"\0016[info ] %s: success in 720Hz",
	};
	int result;

	printk("\0016[info ] %s: %s: enter\n",
	       "syna_dev_set_tp_report_rate", "syna_dev_set_tp_report_rate");
	if (!tcm)
		return -22;
	if ((unsigned int)value >= ARRAY_SIZE(settings)) {
		printk("\0013[error] %s: %s: enable not support",
		       "syna_dev_set_tp_report_rate", "syna_dev_set_tp_report_rate");
		return 0;
	}
	result = syna_tcm_set_dynamic_config(tcm->tcm_dev, 230,
					    settings[value], delay_ms);
	if (result < 0)
		return result;
	printk(messages[value], "syna_dev_set_tp_report_rate");
	return 0;
}
