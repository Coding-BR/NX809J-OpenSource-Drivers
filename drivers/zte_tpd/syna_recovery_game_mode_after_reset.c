// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_dev_set_tp_report_rate(struct syna_tcm *, int, unsigned int);
extern int syna_dev_set_sensibility_level(struct syna_tcm *, int, unsigned int);
extern int syna_dev_set_follow_hand_level(struct syna_tcm *, int, unsigned int);
extern int syna_dev_set_stability_level(struct syna_tcm *, int, unsigned int);

int syna_recovery_game_mode_after_reset(struct syna_tcm *tcm)
{
	struct syna_hw_interface *hw;
	unsigned int delay;

	if (!tcm)
		return -EINVAL;

	hw = tcm->hw_if;
	delay = hw && hw->irq_id && (hw->irq_enabled & 1) ?
		0 : tcm->tcm_dev->command_delay_ms;
	if (tcm->play_game_mode) {
		syna_tcm_set_dynamic_config(tcm->tcm_dev, 213, 3, delay);
		syna_dev_set_tp_report_rate(tcm, tcm->default_report_rate, delay);
		syna_dev_set_sensibility_level(tcm, tcm->touch_level_low, delay);
		syna_dev_set_follow_hand_level(tcm, tcm->touch_level_middle, delay);
		syna_dev_set_stability_level(tcm, tcm->touch_level_high, delay);
	} else {
		syna_dev_set_tp_report_rate(tcm, tcm->default_report_rate, delay);
	}
	return 0;
}
