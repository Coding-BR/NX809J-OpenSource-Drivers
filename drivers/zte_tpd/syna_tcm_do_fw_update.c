// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include <linux/unaligned.h>

int syna_tcm_do_fw_update(struct tcm_dev *tcm, const u8 *image,
			  unsigned int image_size, unsigned int flash_area,
			  bool force_reflash)
{
	struct tcm_fw_image_view parsed;
	const u8 *config, *device_config;
	unsigned int high = 0, low = 0, timing = 0, flags, id_offset;
	u32 image_build;
	int ret;
	bool alternate;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_do_fw_update");
		return -241;
	}
	if (!image || !image_size) {
		printk("\0013[error] %s: Invalid image data\n",
		       "syna_tcm_do_fw_update");
		return -241;
	}
	if (flash_area) {
		high = flash_area >> 16;
		low = flash_area & 0xffff;
		timing = tcm->timing_01e8;
	}
	memset(&parsed, 0, sizeof(parsed));
	printk("\0016[info ] %s: Prepare to do reflash\n",
	       "syna_tcm_do_fw_update");
	ret = syna_tcm_parse_fw_image(image, image_size, &parsed);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to parse firmware image\n",
		       "syna_tcm_do_fw_update");
		return ret;
	}
	flags = 9;
	if (!(force_reflash & 1)) {
		if (parsed.configuration.size < 0x22) {
			printk("\0013[error] %s: Invalid application config in image file\n",
			       "syna_tcm_compare_image_id_info");
			return 0;
		}
		alternate = ((const u8 *)tcm)[8] == 2;
		id_offset = alternate ? 0x10 : 0x0e;
		/* The alternate layout needs two additional bytes. */
		config = parsed.configuration.data;
		if (!config || parsed.configuration.size < (alternate ? 0x24 : 0x22))
			return -241;
		image_build = get_unaligned_le32(config + id_offset);
		printk("\0015[info ] %s: Device firmware ID: %d, image build id: %d\n",
		       "syna_tcm_compare_image_id_info", tcm->build_id, image_build);
		if (image_build == tcm->build_id) {
			device_config = tcm->application_info.customer_config_id;
			if (!memcmp(config + (alternate ? 0x14 : 0x12),
				    device_config, 16)) {
				printk("\0015[info ] %s: No need to do reflash\n",
				       "syna_tcm_compare_image_id_info");
				return 0;
			}
			flags = 1;
			printk("\0015[info ] %s: Different Config ID\n",
			       "syna_tcm_compare_image_id_info");
			printk("\0015[info ] %s: Update config only\n",
			       "syna_tcm_compare_image_id_info");
		} else {
			printk("\0015[info ] %s: Image build ID and device fw ID mismatched\n",
			       "syna_tcm_compare_image_id_info");
			printk("\0015[info ] %s: Update firmware and config\n",
			       "syna_tcm_compare_image_id_info");
		}
	}
	return syna_tcm_do_fw_update_ex(tcm, &parsed, flags, high, low, timing, 1);
}
