// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

static __always_inline int zte_tpd_release_distance(int a, int b)
{
	return a > b ? a - b : b - a;
}

static __always_inline bool zte_tpd_any_contact(void)
{
	int i;

	for (i = 0; i < 9; i++)
		if (point_report_info[i].field_83 & 1)
			return true;
	return point_report_info[9].field_83 == 1;
}

void tpd_touch_release(struct input_dev *input, u16 id)
{
	struct ztp_device *dev = (void *)(unsigned long)tpd_cdev;
	struct point_info_struct *point;
	u32 elapsed;

	if (!input || id >= ARRAY_SIZE(point_report_info))
		return;
	point = &point_report_info[id];
	if (point->field_83 == 1) {
		mutex_lock(&dev->report_mutex);
		input_event(input, EV_ABS, ABS_MT_SLOT, id);
		input_mt_report_slot_state(input, MT_TOOL_FINGER, false);
		elapsed = jiffies_to_msecs(jiffies - point->last_stamp);
		point->duration = elapsed;
		if (is_fake_sleep_mode &&
		    jiffies_to_msecs(jiffies - point->last_stamp) <= 149 &&
		    zte_tpd_release_distance(point->down_x, point->up_x) <= 49 &&
		    zte_tpd_release_distance(point->down_y, point->up_y) <= 49)
			ufp_report_gesture_uevent("single_tap=true");
		if ((is_screen_off_awake_mode | is_fake_sleep_mode) &&
		    jiffies_to_msecs(jiffies - point->previous_stamp) <= 299 &&
		    jiffies_to_msecs(jiffies - point->last_stamp) <= 149 &&
		    zte_tpd_release_distance(point->down_x, point->up_x) <= 49 &&
		    zte_tpd_release_distance(point->down_y, point->up_y) <= 49 &&
		    zte_tpd_release_distance(point->down_x, point->previous_x) <= 999 &&
		    zte_tpd_release_distance(point->down_y, point->previous_y) <= 999)
			ufp_report_gesture_uevent("double_tap=true");
		mutex_unlock(&dev->report_mutex);

		if (point->duration < dev->ghost_start_time && !(point->field_5a & 1)) {
			u8 threshold = (s32)dev->active_touch_count > 2 ?
				dev->ghost_multi_time : dev->ghost_single_time;

			if (!(dev->ghost_work_pending & 1)) {
				dev->ghost_work_pending = 1;
				queue_delayed_work(dev->control_queue, &dev->ghost_work, 500);
			}
			if (ghost_check_area(point)) {
				if (point->duration < threshold)
					point->ghost_count++;
				point->ghost_active++;
			}
		}
		dev->active_touch_count--;
	}

	if (dev->edge_enabled == 1 && !(point->field_56 & 1) &&
	    point->timestamp &&
	    jiffies_to_msecs(jiffies - point->timestamp) < dev->edge_replay_ms &&
	    dev->report_queue && !zte_tpd_any_contact()) {
		struct input_dev *edge_input = point->input;

		mutex_lock(&dev->report_mutex);
		input_event(edge_input, EV_ABS, ABS_MT_SLOT, id);
		input_mt_report_slot_state(edge_input, MT_TOOL_FINGER, true);
		input_event(edge_input, EV_KEY, BTN_TOUCH, 1);
		input_event(edge_input, EV_ABS, ABS_MT_POSITION_X, point->x);
		input_event(edge_input, EV_ABS, ABS_MT_POSITION_Y, point->y);
		if (point->touch_minor)
			input_event(edge_input, EV_ABS, ABS_MT_PRESSURE, point->touch_minor);
		if (point->touch_major)
			input_event(edge_input, EV_ABS, ABS_MT_TOUCH_MAJOR, point->touch_major);
		input_event(edge_input, EV_SYN, SYN_REPORT, 0);
		point->field_84 = 1;
		mutex_unlock(&dev->report_mutex);
		queue_delayed_work(dev->report_queue, &dev->edge_release[id], 13);
	}

	point->timestamp = 0;
	point->field_83 = 0;
	point->field_80 = 0;
	point->field_51 = 0;
	point->field_55 = 0;
	point->field_56 = 0;
	point->field_57 = 0;
	point->field_58 = 0;
	point->field_59 = 0;
	point->field_5a = 0;
	if (is_fake_sleep_mode | is_screen_off_awake_mode) {
		point->previous_x = point->down_x;
		point->previous_y = point->down_y;
		point->previous_stamp = point->last_stamp;
	}
}
EXPORT_SYMBOL_GPL(tpd_touch_release);
