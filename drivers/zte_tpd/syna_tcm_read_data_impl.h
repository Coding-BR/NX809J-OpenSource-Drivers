// SPDX-License-Identifier: GPL-2.0-only
#ifndef SYNA_TCM_READ_DATA_IMPL_H
#define SYNA_TCM_READ_DATA_IMPL_H
#include "defs.h"

extern int syna_tcm_set_up_flash_access(struct tcm_dev *,
				       struct tcm_flash_access *, unsigned int,
				       unsigned int);
extern int syna_tcm_read_flash_boot_cs_config(struct tcm_dev *,
					     struct tcm_flash_access *,
					     struct tcm_buffer *, unsigned int,
					     unsigned int, unsigned int);
extern int syna_tcm_read_flash_mtp_config(struct tcm_dev *,
					 struct tcm_flash_access *,
					 struct tcm_buffer *, unsigned int,
					 unsigned int, unsigned int);

static __always_inline int syna_tcm_read_data_impl(struct tcm_dev *tcm,
		char *data, unsigned int length, unsigned int offset,
		unsigned int delay_mode, bool mtp)
{
	struct tcm_flash_access access = {};
	struct tcm_buffer buffer = {};
	struct device *device;
	u32 timeout = 0, delay = 0, size = 0;
	int ret;

	if (!tcm || !data || !length)
		return -241;
	if (delay_mode) {
		timeout = tcm->command_delay_ms;
		delay = tcm->timing_01e8;
	}
	mutex_init((struct mutex *)buffer.mutex);
	ret = syna_tcm_set_up_flash_access(tcm, &access, timeout, delay);
	if (ret < 0)
		goto out;
	if (mtp && !access.boot_info) {
		ret = -EINVAL;
		goto out;
	}
	if (mtp && ((const u8 *)access.boot_info)[0] <= 2)
		goto out;
	if (access.write_block_size)
		size = DIV_ROUND_UP(length, access.write_block_size) *
		       access.write_block_size;
	if (mtp)
		ret = syna_tcm_read_flash_mtp_config(tcm, &access, &buffer,
						    size, offset, delay_mode);
	else
		ret = syna_tcm_read_flash_boot_cs_config(tcm, &access, &buffer,
						       size, offset, delay_mode);
	if (ret < 0)
		goto out;
	if (!buffer.data || buffer.buf_size < length) {
		ret = -EINVAL;
		goto out;
	}
	memcpy(data, buffer.data, length);
	ret = 0;
out:
	if (tcm->firmware_mode == 11)
		syna_tcm_switch_fw_mode(tcm, 1, delay);
	device = syna_request_managed_device();
	if (device && buffer.data)
		devm_kfree(device, buffer.data);
	/* The second stock scratch buffer is empty. */
	syna_request_managed_device();
	return ret;
}
#endif
