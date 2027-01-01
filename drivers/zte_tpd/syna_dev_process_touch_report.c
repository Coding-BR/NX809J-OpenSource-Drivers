// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* Notify the platform of a large-area contact at most three times. */
static void syna_report_large_area(struct syna_tcm *tcm)
{
	struct platform_device *pdev = ufp_tp_ops.pdev;
	char *env[] = { "large_area=true", NULL };

	if (!tcm->large_area_report_enabled || !pdev)
		return;
	if (large_area_ignore_count >= 0) {
		large_area_ignore_count--;
		return;
	}
	if (large_area_uevent_count <= 2) {
		kobject_uevent_env(&pdev->dev.kobj, KOBJ_CHANGE, env);
		large_area_uevent_count++;
	}
}

int syna_dev_process_touch_report(u8 code, const u8 *data,
				  unsigned int length, void *context)
{
	struct syna_tcm *tcm = context;
	struct ztp_device *cdev;
	struct input_dev *input;
	unsigned int count, i, active = 0;
	int ret;

	if (!tcm || code != 17)
		return -EINVAL;
	if (tcm->report_block_count >= 1 && tcm->report_block_override != 1)
		return 0;

	if (tcm->frame_capture_enabled) {
		size_t size = min_t(size_t, length, 204800);

		memcpy(tcm->frame_storage, data, size);
		tcm->report_frame_length = size;
		tcm->frame_available = 1;
		_wake_up(&tcm->frame_wait, TASK_INTERRUPTIBLE, 1, NULL);
	}

	ret = syna_tcm_parse_touch_report(tcm->tcm_dev, data, length,
					  tcm->touch_header);
	if (ret < 0)
		return ret;
	input = tcm->input;
	if (!input)
		return 0;
	count = tcm->tcm_dev->max_objects;
	cdev = tpd_zlog_device();

	mutex_lock(&tcm->input_mutex);
	if (tcm->power_state == 2 && tcm->irq_wake_enabled == 1) {
		if (tcm->report_gesture == 1)
			ufp_report_gesture_uevent("double_tap=true");
		else if (tcm->report_gesture == 16)
			ufp_report_gesture_uevent("single_tap=true");
	}
	if (tcm->report_gesture == 128)
		report_ufp_uevent(1);
	else if (tcm->report_gesture == 129)
		report_ufp_uevent(0);

	if (tcm->power_state == 2)
		goto unlock;

	/* Stock accepts ten objects. Reject an invalid count before indexing. */
	if (count > ARRAY_SIZE(tcm->touch_objects)) {
		ret = -EINVAL;
		goto unlock;
	}
	for (i = 0; i < count; i++) {
		struct syna_touch_object *obj = &tcm->touch_objects[i];
		u8 status = obj->status;

		if (status == 6)
			syna_report_large_area(tcm);
		if (status || tcm->previous_touch_status[i]) {
			if (status == 1 || status == 2) {
				u32 x = obj->x, y = obj->y;
				u32 major = max(obj->width_x, obj->width_y);
				u32 minor = min(obj->width_x, obj->width_y);

				if (tcm->boot_mode == 4) {
					x /= 10;
					y /= 10;
				}
				if (cdev->one_key_enabled == 1 && tcm->boot_mode != 4) {
					tpd_touch_press(input, x, y, i, major, 0);
					one_key_report(1, x, y, i);
				} else {
					input_event(input, EV_ABS, ABS_MT_SLOT, i);
					input_mt_report_slot_state(input, MT_TOOL_FINGER, true);
					input_event(input, EV_KEY, BTN_TOUCH, 1);
					input_event(input, EV_KEY, BTN_TOOL_FINGER, 1);
					input_event(input, EV_ABS, ABS_MT_POSITION_X, x);
					input_event(input, EV_ABS, ABS_MT_POSITION_Y, y);
					input_event(input, EV_ABS, ABS_MT_TOUCH_MAJOR, major);
					input_event(input, EV_ABS, ABS_MT_TOUCH_MINOR, minor);
				}
				active++;
			} else if (!status) {
				if (cdev->one_key_enabled != 1 || tcm->boot_mode == 4) {
					input_event(input, EV_ABS, ABS_MT_SLOT, i);
					input_mt_report_slot_state(input, MT_TOOL_FINGER, false);
				} else {
					tpd_touch_release(input, i);
					one_key_report(0, -1, -1, i);
				}
			}
		}
		tcm->previous_touch_status[i] = status;
	}
	if (!active) {
		input_event(input, EV_KEY, BTN_TOUCH, 0);
		input_event(input, EV_KEY, BTN_TOOL_FINGER, 0);
	}
	input_event(input, EV_SYN, SYN_REPORT, 0);
unlock:
	mutex_unlock(&tcm->input_mutex);
	return ret < 0 ? ret : 0;
}
