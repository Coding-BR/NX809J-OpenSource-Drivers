// SPDX-License-Identifier: GPL-2.0-only
#include <linux/device.h>
#include <linux/kobject.h>
#include <linux/string.h>
#include "defs.h"

ssize_t syna_sysfs_info_show(struct kobject *kobj,
			     struct kobj_attribute *attr, char *buf)
{
	struct syna_tcm *tcm = dev_get_drvdata(kobj_to_dev(kobj->parent));
	struct tcm_dev *dev = tcm->tcm_dev;
	u8 mode = dev->identification_info.mode;
	size_t used = 0;
	unsigned int i;

#define APPEND_INFO(...) \
	do { used += scnprintf(buf + used, 4096 - used, __VA_ARGS__); } while (0)

	APPEND_INFO("Driver version:     %d.%s\n", 1, "9.0");
	APPEND_INFO("Core lib version:   %d.%02d\n\n", 2, 12);
	if (tcm->power_state == 3) {
		APPEND_INFO("Device in BARE connection\n");
		goto out;
	}
	if (!(tcm->connected & 1)) {
		APPEND_INFO("Device is NOT connected\n");
		goto out;
	}

	APPEND_INFO("Character Dev. Node: /dev/%s* (ref. count:%d)\n\n",
		    "tcm", tcm->report_block_count);
	APPEND_INFO("TouchComm version:  %d\n", dev->identification_info.version);
	if (mode == 11)
		APPEND_INFO("Firmware mode:      Bootloader, 0x%02x\n", mode);
	else if (mode == 1)
		APPEND_INFO("Firmware mode:      Application Firmware, 0x%02x\n", mode);
	else
		APPEND_INFO("Firmware mode:      Mode 0x%02x\n", mode);

	APPEND_INFO("Part number:        ");
	/* The stock interface copies all 16 bytes, including embedded zeroes. */
	memcpy(buf + used, dev->identification_info.part_number,
	       sizeof(dev->identification_info.part_number));
	used += sizeof(dev->identification_info.part_number);
	APPEND_INFO("\n");
	APPEND_INFO("Packrat number:     %d\n\n", dev->build_id);

	if (mode == 1) {
		APPEND_INFO("Config ID:          ");
		for (i = 0; i < sizeof(dev->customer_config_id); i++)
			APPEND_INFO("0x%2x ", dev->customer_config_id[i]);
		APPEND_INFO("\n");
		APPEND_INFO("Max X & Y:          %d, %d\n", dev->max_x, dev->max_y);
		APPEND_INFO("Num of objects:     %d\n", dev->max_objects);
		APPEND_INFO("Num of cols & rows: %d, %d\n",
			    dev->num_of_image_cols, dev->num_of_image_rows);
		APPEND_INFO("Max. Read Size:     %d bytes\n", dev->max_read_size);
		APPEND_INFO("Max. Write Size:    %d bytes\n", dev->max_write_size);
	}
out:
#undef APPEND_INFO
	return used;
}
