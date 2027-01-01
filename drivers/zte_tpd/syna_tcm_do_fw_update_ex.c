// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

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
