// SPDX-License-Identifier: GPL-2.0-only
void tpd_touch_report(struct input_dev *input, u16 x, u16 y, u16 id,
		      u8 touch_major, u8 pressure)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	mutex_lock(&ztp->report_mutex);
	input_mt_slot(input, id);
	input_mt_report_slot_state(input, MT_TOOL_FINGER, true);
	input_report_key(input, BTN_TOUCH, 1);
	input_report_abs(input, ABS_MT_POSITION_X, x);
	input_report_abs(input, ABS_MT_POSITION_Y, y);
	if (pressure)
		input_report_abs(input, ABS_MT_PRESSURE, pressure);
	if (touch_major)
		input_report_abs(input, ABS_MT_TOUCH_MAJOR, touch_major);
	mutex_unlock(&ztp->report_mutex);
}
