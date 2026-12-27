// SPDX-License-Identifier: GPL-2.0-only
int syna_dev_enter_normal_sensing(struct syna_tcm *tcm)
{
	unsigned int delay = tcm->hw_if->irq_id && tcm->hw_if->irq_enabled ?
		0 : tcm->tcm_dev->command_delay_ms;
	int ret;

	ret = syna_tcm_sleep(tcm->tcm_dev, false, delay);
	if (ret < 0)
		return ret;
	if (((u8 *)tcm)[1409] == 1) {
		ret = syna_dev_enable_lowpwr_gesture((_QWORD *)tcm, 0, delay);
		if (ret < 0)
			return ret;
		msleep(100);
	}
	return 0;
}
