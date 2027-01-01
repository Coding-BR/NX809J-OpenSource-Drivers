// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* Restore the controller after display resume. The offsets of the recovered
 * state fields are checked in zte_tpd_syna_layout.h.
 */
int syna_dev_resume(struct device *dev)
{
	struct syna_tcm *tcm = dev_get_drvdata(dev);
	struct syna_hw_interface *hw;
	unsigned int delay;
	u8 event = 0;
	int ret = 0;
	int attempt;

	if (!tcm)
		return -EINVAL;

	hw = tcm->hw_if;
	delay = hw->irq_id && (hw->irq_enabled & 1) ?
		0 : tcm->tcm_dev->command_delay_ms;

	if (tcm->power_state == 1)
		return 0;

	if (ufp_tp_ops.field_a0 == 1 && !tcm->resume_gesture_mode_05d4) {
		wait_for_completion_timeout(&ufp_tp_ops.gesture_complete, 625);
		ufp_tp_ops.field_a0 = 0;
		report_ufp_uevent(0);
	}

	tcm->power_state = 1;
	large_area_uevent_count = 0;
	if (tcm->lowpwr_gesture_available == 1 && hw->tcm_platform.enable_irq)
		hw->tcm_platform.enable_irq(&hw->tcm_platform, false);

	if (tcm->resume_gesture_mode_05d4 &&
	    (ufp_tp_ops.field_a1 | ufp_tp_ops.field_a0)) {
		ret = syna_dev_enter_normal_sensing(tcm);
		if (ret < 0)
			goto restore_irq;
	} else if (hw->hw_reset) {
		hw->hw_reset(hw);
		if (!(hw->irq_enabled & 1)) {
			for (attempt = 0; attempt < 10; attempt++) {
				ret = syna_tcm_get_event_data(tcm->tcm_dev, &event, 0);
				if (ret < 0)
					goto restore_irq;
				if (event == 16)
					break;
				msleep(50);
			}
		}
	} else {
		ret = syna_tcm_reset(tcm->tcm_dev, delay);
		if (ret < 0)
			goto restore_irq;
	}

	ret = syna_dev_set_up_app_fw(tcm);
	if (ret >= 0) {
		ufp_tp_ops.field_a2 = 0;
		ufp_tp_ops.pending_flags = 0;
	}

restore_irq:
	if (!(hw->irq_enabled & 1) && hw->tcm_platform.enable_irq)
		hw->tcm_platform.enable_irq(&hw->tcm_platform, true);

	tcm->suspend_skip_sleep = 0;
	syna_tcm_set_dynamic_config(tcm->tcm_dev, 212, 3, delay);
	if (READ_ONCE(syna_usb_detect_flag))
		syna_dev_set_charger_mode(tcm, 1, delay);
	syna_dev_set_display_rotation(tcm, tcm->resume_rotation_0608, delay);

	if (tcm->play_game_mode) {
		syna_dev_set_play_game(tcm, 1, delay);
		syna_dev_set_tp_report_rate(tcm, tcm->default_report_rate, delay);
		syna_dev_set_sensibility_level(tcm, tcm->touch_level_low, delay);
		syna_dev_set_follow_hand_level(tcm, tcm->touch_level_middle, delay);
		ret = syna_dev_set_stability_level(tcm, tcm->touch_level_high, delay);
	} else {
		ret = syna_dev_set_tp_report_rate(tcm, tcm->default_report_rate, delay);
	}

	tcm->resume_state_05e8 = tcm->resume_state_05ec;
	tcm->resume_state_05f0 = tcm->resume_state_05f4;
	return ret;
}
