// SPDX-License-Identifier: GPL-2.0-only
#include <linux/err.h>
#include "defs.h"

void syna_ts_register_for_panel_events(struct syna_tcm *tcm)
{
	void *cookie;

	if (!tcm)
		return;

	cookie = panel_event_notifier_register(PANEL_EVENT_NOTIFICATION_PRIMARY,
			PANEL_EVENT_NOTIFIER_CLIENT_PRIMARY_TOUCH, active_panel,
			syna_ts_panel_notifier_callback, tcm);
	if (IS_ERR_OR_NULL(cookie)) {
		printk("\0013[error] %s: Failed to register for panel events\n", __func__);
		return;
	}

	printk("\0016[info ] %s: registered for panel notifications panel: 0x%p\n",
	       __func__, active_panel);
	tcm->panel_cookie = cookie;
}
