// SPDX-License-Identifier: GPL-2.0-only
void point_report_reset(int id)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	struct point_info_struct *point;

	if ((unsigned int)id >= ARRAY_SIZE(point_report_info))
		return;
	point = &point_report_info[id];
	if (!point->field_84)
		return;

	pr_info("tpd: reset edge touch id=%d\n", id);
	point->field_84 = 0;
	mutex_lock(&ztp->report_mutex);
	input_mt_slot(point->input, id);
	input_mt_report_slot_state(point->input, MT_TOOL_FINGER, false);
	input_sync(point->input);
	mutex_unlock(&ztp->report_mutex);
	usleep_range(1000, 1100);
}
