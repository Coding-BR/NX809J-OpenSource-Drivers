// SPDX-License-Identifier: GPL-2.0-only
#include <linux/delay.h>
#include <linux/gpio.h>
#include <linux/gpio/consumer.h>
#include "defs.h"

int syna_dev_connect(struct syna_tcm *tcm)
{
	struct tcm_dev *dev = tcm->tcm_dev;
	struct syna_hw_interface *hw;
	struct device *parent;
	const char *fn = "syna_dev_connect";
	bool dispatcher_registered;
	int ret;

	if (!dev) {
		printk("\0013[error] %s: Invalid tcm_dev\n", fn);
		return -EINVAL;
	}
	if (tcm->connected == 1) {
		printk("\0016[info ] %s: Device %s already connected\n", fn, "synaptics_tcm");
		return 0;
	}
	hw = tcm->hw_if;
	if (hw->power_on) {
		if (hw->power_on(hw, true) < 0)
			return -ENODEV;
		if ((int)hw->power_delay_ms > 0)
			msleep(hw->power_delay_ms);
	}
	if (hw->hw_reset)
		hw->hw_reset(hw);
	ret = syna_tcm_detect_device(dev, 1, false);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to detect the device\n", fn);
		return ret;
	}
	if (dev->firmware_mode == 1) {
		ret = syna_dev_set_up_app_fw(tcm);
		if (ret < 0) {
			printk("\0013[error] %s: Fail to set up application firmware\n", fn);
			printk("\0016[info ] %s: Switch device to bootloader mode instead\n", fn);
			syna_tcm_switch_fw_mode(dev, 11, dev->timing_01e8);
		} else {
			ret = syna_dev_set_up_input_device(tcm);
			if (ret < 0) {
				printk("\0013[error] %s: Fail to set up input device\n", fn);
				return ret;
			}
		}
	} else {
		printk("\0015[info ] %s: Application firmware not running, current mode: %02x\n", fn, dev->firmware_mode);
		if (dev->firmware_mode == 11 && syna_tcm_get_boot_info(dev, NULL, 20) >= 0)
			printk("\0016[info ] %s: Bootloader status: 0x%x\n", fn, dev->boot_info.reserved_01[0]);
	}
	ret = syna_tcm_set_report_dispatcher(dev, 16, syna_dev_process_unexpected_reset, tcm);
	dispatcher_registered = ret >= 0;
	if (ret < 0)
		printk("\0013[error] %s: Fail to register the handling function of unexpected reset\n", fn);
	parent = syna_request_managed_device();
	if (!parent) {
		ret = -EINVAL;
		printk("\0013[error] %s: Invalid managed device\n", "syna_dev_request_irq");
		goto irq_failed;
	}
	if (hw->irq_gpio < 0) {
		ret = -EINVAL;
		printk("\0013[error] %s: Invalid IRQ GPIO\n", "syna_dev_request_irq");
		goto irq_failed;
	}
	hw->irq_id = gpiod_to_irq(gpio_to_desc(hw->irq_gpio));
	ret = devm_request_threaded_irq(parent, hw->irq_id, NULL, syna_dev_isr,
					hw->irq_flags, "synaptics_tcm", tcm);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to request threaded irq\n", "syna_dev_request_irq");
		goto irq_failed;
	}
	hw->irq_enabled = 1;
	printk("\0016[info ] %s: Interrupt handler registered\n", "syna_dev_request_irq");
	tcm->reflash_queue = alloc_workqueue("%s", 0x6000a, 1, "syna_reflash");
	if (!tcm->reflash_queue) {
		/* A delayed work item cannot be queued on a null workqueue. */
		devm_free_irq(parent, hw->irq_id, tcm);
		hw->irq_id = 0;
		hw->irq_enabled = 0;
		if (dispatcher_registered)
			syna_tcm_set_report_dispatcher(dev, 16, NULL, NULL);
		ret = -ENOMEM;
		goto irq_failed;
	}
	INIT_DELAYED_WORK(&tcm->reflash_work, syna_dev_reflash_startup_work);
	queue_delayed_work_on(32, tcm->reflash_queue, &tcm->reflash_work, 50);
	tcm->power_state = 1;
	tcm->connected = 1;
	printk("\0016[info ] %s: Config: max. write size(%d), max. read size(%d)\n",
	       "syna_dev_show_info", dev->max_write_size, dev->max_read_size);
	printk("\0016[info ] %s: Config: startup reflash(%s), hw reset(%s), rst on resume(%s)\n",
	       "syna_dev_show_info", "yes", hw->hw_reset ? "yes" : "no", "yes");
	printk("\0016[info ] %s: Config: lpwg mode(%s), custom tp config(%s) helper work(%s)\n",
	       "syna_dev_show_info", tcm->lowpwr_gesture_available ? "yes" : "no", "no", "yes");
	printk("\0016[info ] %s: Device %s connected\n", fn, "synaptics_tcm");
	return 0;
irq_failed:
	printk("\0013[error] %s: Fail to request the interrupt line\n", fn);
	if (tcm->input) {
		input_unregister_device(tcm->input);
		tcm->input = NULL;
	}
	return ret;
}
