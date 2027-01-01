// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_dev_free_input_events(struct syna_tcm *tcm)
{
	struct input_dev *input = tcm->input;
	unsigned int slot;

	if (!input)
		return;

	mutex_lock(&tcm->input_mutex);
	for (slot = 0; slot < ARRAY_SIZE(point_report_info); slot++) {
		input_event(input, EV_ABS, ABS_MT_SLOT, slot);
		input_mt_report_slot_state(input, MT_TOOL_FINGER, false);
		tpd_touch_release(input, slot);
		one_key_report(0, -1, -1, slot);
	}
	input_event(input, EV_KEY, BTN_TOUCH, 0);
	input_event(input, EV_KEY, BTN_TOOL_FINGER, 0);
	if (ufp_tp_ops.field_a1 | ufp_tp_ops.field_a0) {
		ufp_tp_ops.field_a2 = 1;
		printk(unk_3A18D, __func__);
	}
	report_ufp_uevent(0);
	input_sync(input);
	mutex_unlock(&tcm->input_mutex);
}
