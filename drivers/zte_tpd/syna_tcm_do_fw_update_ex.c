// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

struct tcm_fw_partition_view {
	u8 valid;
	u8 reserved_01[7];
	const u8 *data;
	u32 size;
	u32 reserved_14;
	u8 id;
	u8 reserved_19[7];
};

struct tcm_fw_image_view {
	u32 image_size;
	u8 reserved_04[0x2c];
	struct tcm_fw_partition_view firmware;
	u8 reserved_50[0x20];
	struct tcm_fw_partition_view configuration;
};
static_assert(offsetof(struct tcm_fw_image_view, firmware) == 0x30);
static_assert(offsetof(struct tcm_fw_image_view, firmware.size) == 0x40);
static_assert(offsetof(struct tcm_fw_image_view, configuration) == 0x70);
static_assert(offsetof(struct tcm_fw_image_view, configuration.size) == 0x80);

extern int syna_tcm_set_up_flash_access(struct tcm_dev *, struct tcm_flash_access *,
				       unsigned int, unsigned int);
extern int syna_tcm_update_flash_block(struct tcm_dev *, struct tcm_flash_access *,
				       const struct tcm_fw_partition_view *,
				       unsigned int, unsigned int, unsigned int);
extern int syna_tcm_reset(struct tcm_dev *, unsigned int);

/* Coordinate the stock sequence. All flash operations are mocked in offline tests. */
int syna_tcm_do_fw_update_ex(struct tcm_dev *tcm,
			    const struct tcm_fw_image_view *image, unsigned int flags,
			    unsigned int arg3, unsigned int arg4,
			    unsigned int delay_mode, u8 option)
{
	struct tcm_flash_access access = {};
	int ret;

	if (!tcm || !image || !image->image_size)
		return -241;
	mutex_init((struct mutex *)access.buffer.mutex);
	tcm->flash_update_flag_0388 = 1;
	if (tcm->firmware_mode == 11 ||
	    (tcm->firmware_mode == 1 &&
	     (tcm->application_info.status[0] || tcm->application_info.status[1])))
		flags |= 9;
	if (flags & 8)
		access.field_8c += image->firmware.size;
	if (flags & 1)
		access.field_8c += image->configuration.size;
	ret = syna_tcm_set_up_flash_access(tcm, &access,
					 delay_mode ? tcm->command_delay_ms : 0,
					 delay_mode);
	if (ret < 0)
		goto done;
	if (tcm->firmware_mode == 11) {
		if (flags & 8) {
			ret = syna_tcm_update_flash_block(tcm, &access, &image->firmware,
							 arg3, arg4, access.feature_88 & option & 1);
			if (ret < 0)
				goto done;
		}
		if (flags & 1) {
			ret = syna_tcm_update_flash_block(tcm, &access, &image->configuration,
							 arg3, arg4, 0);
			if (ret < 0)
				goto done;
		}
	}
	ret = syna_tcm_reset(tcm, delay_mode);
done:
	tcm->flash_update_flag_0388 = 0;
	if (access.buffer.data) {
		struct device *device = syna_request_managed_device();

		if (device)
			devm_kfree(device, access.buffer.data);
	} else {
		/* The stock path also queries the managed device for an empty buffer. */
		syna_request_managed_device();
	}
	return ret;
}
