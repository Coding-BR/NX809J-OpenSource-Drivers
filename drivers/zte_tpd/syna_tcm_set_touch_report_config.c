// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_set_touch_report_config(struct tcm_dev *tcm, char *config,
				     unsigned int length, unsigned int delay_ms)
{
	struct device *device;
	u8 *buffer;
	u16 capacity;
	int result;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_set_touch_report_config");
		return -241;
	}
	if (!config || !length) {
		printk("\0013[error] %s: Invalid given config data\n",
		       "syna_tcm_set_touch_report_config");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Not in application fw mode, mode: %d\n",
		       "syna_tcm_set_touch_report_config", tcm->firmware_mode);
		return -241;
	}
	if (!delay_ms && !(tcm->transport->flags & 1)) {
		delay_ms = tcm->command_delay_ms;
		printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
		       "syna_tcm_set_touch_report_config");
	}
	if (!(tcm->application_info.version[0] | tcm->application_info.version[1])) {
		printk("\0013[error] %s: Invalid application information\n",
		       "syna_tcm_set_touch_report_config");
		return -241;
	}
	capacity = tcm->application_info.max_touch_report_config_size[0] |
		   (tcm->application_info.max_touch_report_config_size[1] << 8);
	if (length > capacity) {
		printk("\0013[error] %s: Invalid config size: %d (max: %d)\n",
		       "syna_tcm_set_touch_report_config", length, capacity);
		return -241;
	}
	device = syna_request_managed_device();
	if (!device) {
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_alloc");
		goto allocation_failed;
	}
	buffer = devm_kmalloc(device, capacity, GFP_KERNEL | __GFP_ZERO);
	if (!buffer)
		goto allocation_failed;
	/* Both pointers and the length were checked before allocation. */
	memcpy(buffer, config, length);
	result = tcm->write_message(tcm, 38, buffer, capacity, NULL, delay_ms);
	if (result < 0)
		printk("\0013[error] %s: Fail to write command CMD_SET_TOUCH_REPORT_CONFIG\n",
		       "syna_tcm_set_touch_report_config");
	else
		printk("\0016[info ] %s: Set touch config done\n",
		       "syna_tcm_set_touch_report_config");
	device = syna_request_managed_device();
	if (device)
		devm_kfree(device, buffer);
	else
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_free");
	return result;

allocation_failed:
	printk("\0013[error] %s: Fail to allocate memory for touch config setting\n",
	       "syna_tcm_set_touch_report_config");
	return -243;
}
