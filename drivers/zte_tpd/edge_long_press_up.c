// SPDX-License-Identifier: GPL-2.0-only
/* Delayed release of a touch near the edge of the display. */
void edge_long_press_up(struct input_dev *input, u16 index)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	struct point_info_struct *point;
	unsigned int i;

	if (index >= ARRAY_SIZE(point_report_info))
		return;
	point = &point_report_info[index];
	if (!point->field_84)
		return;

	mutex_lock(&ztp->report_mutex);
	input_mt_slot(input, index);
	input_mt_report_slot_state(input, MT_TOOL_FINGER, false);
	for (i = 0; i < ARRAY_SIZE(point_report_info); ++i) {
		struct point_info_struct *other = &point_report_info[i];

		if (i != index && (other->field_83 || other->field_84))
			break;
	}
	if (i == ARRAY_SIZE(point_report_info))
		input_report_key(input, BTN_TOUCH, 0);
	input_sync(input);
	mutex_unlock(&ztp->report_mutex);
	point->field_84 = 0;
	pr_info("tpd: edge up id=%u x=%d y=%d\n", index, point->x, point->y);
}
