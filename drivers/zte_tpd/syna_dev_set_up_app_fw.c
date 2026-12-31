// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_up_app_fw(struct syna_tcm *tcm)
{
	struct syna_hw_interface *hw;
	struct tcm_dev *dev;
	unsigned int delay;
	int ret;

	if (!tcm)
		return -EINVAL;
	hw = tcm->hw_if;
	dev = tcm->tcm_dev;
	/* The stock check tests the address of the embedded IRQ GPIO. */
	if ((unsigned long)hw != -offsetof(struct syna_hw_interface, irq_gpio) &&
	    hw->irq_id && (hw->irq_enabled & 1))
		delay = 0;
	else
		delay = dev->command_delay_ms;

	if (dev->firmware_mode != 1) {
		printk("\0015[info ] %s: Application firmware not running, current mode: %02x\n",
		       "syna_dev_set_up_app_fw", dev->firmware_mode);
		return -EINVAL;
	}
	ret = syna_tcm_get_app_info(dev, &dev->application_info, delay);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to get application info\n", "syna_dev_set_up_app_fw");
		return ret;
	}
	ret = syna_tcm_preserve_touch_report_config(dev, delay);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to preserve touch report config\n", "syna_dev_set_up_app_fw");
		return ret;
	}
	return 0;
}
