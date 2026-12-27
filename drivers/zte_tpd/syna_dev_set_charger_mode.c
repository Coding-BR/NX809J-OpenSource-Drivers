// SPDX-License-Identifier: GPL-2.0-only
int syna_dev_set_charger_mode(struct syna_tcm *tcm, int value, unsigned int delay_ms)
{
	int ret;

	if (!tcm)
		return -EINVAL;
	ret = syna_tcm_set_dynamic_config(tcm->tcm_dev, 7, value, delay_ms);
	return ret < 0 ? ret : 0;
}
