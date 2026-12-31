// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_disconnect(struct syna_tcm *tcm)
{
	struct syna_hw_interface *hw;
	struct tcm_hw_platform *platform;
	struct device *parent;

	/* Stop the reflash worker before unregistering the charger observer. */
	if (tcm->reflash_queue) {
		cancel_delayed_work_sync(&tcm->reflash_work);
		destroy_workqueue(tcm->reflash_queue);
		tcm->reflash_queue = NULL;
	}
	syna_charger_stop(tcm);
	if (!tcm->connected)
		goto already_disconnected;
	hw = tcm->hw_if;
	if (tcm->power_state == 3) {
		printk("\0016[info ] %s: Disconnect from bare mode\n", "syna_dev_disconnect");
		goto power_off;
	}
	if (hw->irq_id) {
		parent = syna_request_managed_device();
		if (parent) {
			if (hw->irq_id < 1)
				goto release_input;
			platform = &hw->tcm_platform;
			if (platform->enable_irq)
				platform->enable_irq(platform, false);
			devm_free_irq(parent, hw->irq_id, tcm);
			hw->irq_id = 0;
			hw->irq_enabled = 0;
			printk("\0016[info ] %s: Interrupt handler released\n", "syna_dev_release_irq");
		} else {
			printk("\0013[error] %s: Invalid managed device\n", "syna_dev_release_irq");
		}
	}
release_input:
	if (tcm->input) {
		input_unregister_device(tcm->input);
		tcm->input = NULL;
	}
	tcm->max_x = 0;
	tcm->max_y = 0;
	tcm->max_objects = 0;
power_off:
	if (hw->power_on)
		hw->power_on(hw, false);
	tcm->power_state = 0;
	tcm->connected = 0;
	printk("\0016[info ] %s: Device %s disconnected\n", "syna_dev_disconnect", "synaptics_tcm");
	return 0;
already_disconnected:
	printk("\0016[info ] %s: %s already disconnected\n", "syna_dev_disconnect", "synaptics_tcm");
	return 0;
}
