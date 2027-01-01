// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_ts_panel_notifier_callback(enum panel_event_notifier_tag tag,
				     struct panel_event_notification *notification,
				     void *client_data)
{
	enum panel_event_notification_type type;

	(void)tag;
	if (!notification) {
		printk(unk_31F2D, notification, client_data);
		return;
	}

	type = notification->notif_type;
	switch (type) {
	case DRM_PANEL_EVENT_BLANK:
		if (panel_enter_low_power == 1) {
			panel_enter_low_power = 0;
			ufp_notifier_cb(0);
			printk(unk_35A7D, notification, client_data);
		}
		if (notification->notif_data.early_trigger == 1)
			change_tp_state(LCDCHANGE_OFF);
		else
			printk(unk_32F7F, notification, client_data);
		return;
	case DRM_PANEL_EVENT_UNBLANK:
		if (panel_enter_low_power == 1) {
			panel_enter_low_power = 0;
			ufp_notifier_cb(0);
		}
		if (notification->notif_data.early_trigger != 1)
			change_tp_state(LCDCHANGE_ON);
		else
			printk(unk_347E1, notification, client_data);
		return;
	case DRM_PANEL_EVENT_BLANK_LP:
		panel_enter_low_power = 1;
		ufp_notifier_cb(1);
		ufp_report_lcd_state();
		return;
	case DRM_PANEL_EVENT_FPS_CHANGE:
		return;
	default:
		printk(unk_3C4D0, type, client_data);
	}
}
