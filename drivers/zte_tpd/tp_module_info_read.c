// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_module_info_read(struct file *file, char __user *buffer, size_t count,
			    loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[200] = { 0 };
	size_t length = 0;

	if (*pos)
		return 0;
	if (dev->cb_init_tpinfo)
		dev->cb_init_tpinfo(dev);

#define APPEND(...) do { \
	if (length > sizeof(text)) \
		goto overflow; \
	length += snprintf(text + length, sizeof(text) - length, __VA_ARGS__); \
} while (0)
	APPEND("TP module: %s(0x%x)\n", dev->module_name, dev->module_id);
	APPEND("IC type : %s\n", dev->chip_name);
	if (dev->i2c_address)
		APPEND("I2C address: 0x%x\n", dev->i2c_address);
	if (dev->spi_number)
		APPEND("Spi num: %d\n", (int)dev->spi_number);
	APPEND("Firmware version : %d\n", (int)dev->firmware_version);
	if (dev->config_version)
		APPEND("Config version:0x%x\n", dev->config_version);
	if (dev->display_version)
		APPEND("Display version:0x%x\n", dev->display_version);
	if (dev->chip_hw_version[0])
		APPEND("Chip hard version:%s\n", dev->chip_hw_version);
	if (dev->fw_update_status[0])
		APPEND("fw update status:%s\n", dev->fw_update_status);
#undef APPEND
	return simple_read_from_buffer(buffer, count, pos, text, length);

overflow:
	asm volatile("brk #0x5512" ::: "memory");
	__builtin_unreachable();
}
