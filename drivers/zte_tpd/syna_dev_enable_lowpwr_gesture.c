// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_enable_lowpwr_gesture(struct syna_tcm *tcm, u8 enable,
				    unsigned int delay_ms)
{
	u8 on = enable & 1;
	int ret;

	if (tcm->lowpwr_gesture_available != 1)
		return 0;
	if ((on && !(tcm->irq_wake_enabled & 1)) || (!on && tcm->irq_wake_enabled)) {
		irq_set_irq_wake(tcm->hw_if->irq_id, on);
		if (on)
			printk("\0016[info ] %s: success enable_irq_wake", "syna_dev_enable_lowpwr_gesture");
		else
			printk("\0016[info ] %s: success disable_irq_wake", "syna_dev_enable_lowpwr_gesture");
		tcm->irq_wake_enabled = on;
	}
	ret = syna_tcm_set_dynamic_config(tcm->tcm_dev, 9, on, delay_ms);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to %s wakeup gesture via dynamic config command\n",
		       "syna_dev_enable_lowpwr_gesture", on ? "enable" : "disable");
		return ret;
	}
	ret = syna_tcm_set_dynamic_config(tcm->tcm_dev, 254,
			tcm->gesture_config_05c4 | (tcm->gesture_config_05b0 << 13), delay_ms);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to set fingerprint gesture mode\n",
		       "syna_dev_enable_lowpwr_gesture");
		return ret;
	}
	printk("\0016[info ] %s: set single gesture is %d, double gesture is %d",
	       "syna_dev_enable_lowpwr_gesture", tcm->gesture_config_05b0, tcm->gesture_config_05c4);
	ret = syna_tcm_set_dynamic_config(tcm->tcm_dev, 212, tcm->gesture_config_05b8 ? 3 : 0, delay_ms);
	if (ret < 0)
		printk("\0013[error] %s: Fail to set fingerprint gesture mode\n",
		       "syna_dev_enable_lowpwr_gesture");
	else
		printk("\0016[info ] %s: set fingerprint gesture mode is %d\n",
		       "syna_dev_enable_lowpwr_gesture", tcm->gesture_config_05b0);
	return ret;
}
