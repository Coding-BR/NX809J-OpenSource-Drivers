// SPDX-License-Identifier: GPL-2.0-only
#include <linux/power_supply.h>

/* Observe the battery. The touch controller needs charging-noise compensation. */
static bool syna_charger_connected(void)
{
	struct power_supply *battery;
	union power_supply_propval value = {};
	int ret;

	battery = power_supply_get_by_name("battery");
	if (!battery)
		return false;
	ret = power_supply_get_property(battery, POWER_SUPPLY_PROP_STATUS, &value);
	power_supply_put(battery);
	return !ret && (value.intval == POWER_SUPPLY_STATUS_CHARGING ||
			value.intval == POWER_SUPPLY_STATUS_FULL);
}

void syna_work_charger_detect_work(struct work_struct *work)
{
	struct syna_tcm *tcm = container_of(to_delayed_work(work),
					    struct syna_tcm, charger_work);
	bool connected = syna_charger_connected();
	unsigned int delay;

	WRITE_ONCE(syna_usb_detect_flag, connected);
	if (connected == syna_work_charger_detect_work_status)
		return;
	if (tcm->pm_resume_wait_bypass == 1) {
		delay = tcm->hw_if->irq_id && tcm->hw_if->irq_enabled ?
			0 : tcm->tcm_dev->command_delay_ms;
		syna_dev_set_charger_mode(tcm, connected, delay);
	}
	syna_work_charger_detect_work_status = connected;
}

void syna_charger_start(struct syna_tcm *tcm)
{
	if (tcm->charger_queue)
		return;
	tcm->charger_queue = alloc_ordered_workqueue("syna_charger_detect", WQ_MEM_RECLAIM);
	if (!tcm->charger_queue)
		return;
	WRITE_ONCE(syna_usb_detect_flag, syna_charger_connected());
	INIT_DELAYED_WORK(&tcm->charger_work, syna_work_charger_detect_work);
	tcm->charger_notifier.notifier_call = syna_charger_notify_call;
	if (power_supply_reg_notifier(&tcm->charger_notifier)) {
		destroy_workqueue(tcm->charger_queue);
		tcm->charger_queue = NULL;
	}
}

void syna_charger_stop(struct syna_tcm *tcm)
{
	if (!tcm->charger_queue)
		return;
	power_supply_unreg_notifier(&tcm->charger_notifier);
	cancel_delayed_work_sync(&tcm->charger_work);
	destroy_workqueue(tcm->charger_queue);
	tcm->charger_queue = NULL;
	syna_work_charger_detect_work_status = false;
	WRITE_ONCE(syna_usb_detect_flag, false);
}
