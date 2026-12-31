// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_suspend(struct device *dev)
{
	struct syna_tcm *tcm = dev_get_drvdata(dev);
	struct syna_hw_interface *hw;
	struct tcm_hw_platform *platform;
	unsigned int delay;
	int ret;

	if (!tcm)
		return -EIO;
	if (tcm->power_state != 1)
		return 0;

	hw = tcm->hw_if;
	if (!hw || !tcm->tcm_dev)
		return -EIO;
	tcm->lowpwr_gesture_available =
		(tcm->gesture_config_05b0 | tcm->gesture_config_05c4) != 0;
	delay = hw->irq_id && (hw->irq_enabled & 1) ?
		0 : tcm->tcm_dev->command_delay_ms;
	if (tcm->lowpwr_gesture_available == 1) {
		ret = syna_dev_enable_lowpwr_gesture(tcm, 1, delay);
		if (ret < 0)
			return -EIO;
	} else if (!(tcm->suspend_skip_sleep & 1)) {
		ret = syna_tcm_sleep(tcm->tcm_dev, true, delay);
		if (ret < 0)
			return -EIO;
	}
	if (tcm->lowpwr_gesture_available == 1 || !(tcm->suspend_skip_sleep & 1))
		msleep(100);

	tcm->power_state = 2;
	syna_dev_free_input_events(tcm);
	syna_tcm_clear_command_processing(tcm->tcm_dev);
	if (!(tcm->lowpwr_gesture_available & 1)) {
		platform = &hw->tcm_platform;
		if (platform->enable_irq)
			platform->enable_irq(platform, false);
	}
	tcm->suspend_aux_05e0 = 0;
	return 0;
}
