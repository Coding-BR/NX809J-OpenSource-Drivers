// SPDX-License-Identifier: GPL-2.0-only
#include <linux/power_supply.h>

int syna_charger_notify_call(struct notifier_block *notifier,
			     unsigned long event, void *data)
{
	struct syna_tcm *tcm = container_of(notifier, struct syna_tcm, charger_notifier);
	struct power_supply *psy = data;

	if (event != PSY_EVENT_PROP_CHANGED || !psy || !psy->desc || !psy->desc->name)
		return NOTIFY_DONE;
	if (!strcmp(psy->desc->name, "usb") || !strcmp(psy->desc->name, "ac"))
		queue_delayed_work(tcm->charger_queue, &tcm->charger_work,
				   msecs_to_jiffies(500));
	return NOTIFY_DONE;
}
