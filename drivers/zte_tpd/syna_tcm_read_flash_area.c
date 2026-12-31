// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "syna_tcm_buf_alloc_impl.h"

extern int syna_tcm_set_up_flash_access(struct tcm_dev *,
				       struct tcm_flash_access *, unsigned int,
				       unsigned int);
extern int syna_tcm_read_flash(struct tcm_dev *, unsigned int, void *,
			       unsigned int, unsigned int);
extern int syna_tcm_read_flash_boot_config(struct tcm_dev *,
					  struct tcm_flash_access *,
					  struct tcm_buffer *, unsigned int);
extern int syna_tcm_read_flash_boot_cs_config(struct tcm_dev *,
					     struct tcm_flash_access *,
					     struct tcm_buffer *, unsigned int,
					     unsigned int, unsigned int);
extern int syna_tcm_read_flash_mtp_config(struct tcm_dev *,
					 struct tcm_flash_access *,
					 struct tcm_buffer *, unsigned int,
					 unsigned int, unsigned int);

static __always_inline int read_lockdown(struct tcm_dev *tcm,
					 struct tcm_flash_access *access,
					 struct tcm_buffer *buffer,
					 unsigned int delay)
{
	struct tcm_buffer scratch = {};
	struct device *device;
	u32 pos, i;
	int ret;

	if (tcm->firmware_mode == 1)
		return -241;
	mutex_init((struct mutex *)scratch.mutex);
	ret = syna_tcm_read_flash_boot_config(tcm, access, &scratch, delay);
	if (ret < 0)
		goto out;
	if (!scratch.data || scratch.data_length < 136) {
		ret = -EINVAL;
		goto out;
	}
	if (!buffer->data && buffer->buf_size >= 8) {
		ret = -EINVAL;
		goto out;
	}
	ret = syna_tcm_buf_alloc_impl(buffer, 8);
	if (ret < 0)
		goto out;
	if (!buffer->data) {
		ret = -EINVAL;
		goto out;
	}
	pos = scratch.data_length - 8;
	for (i = 0; i < 16; i++, pos -= 8)
		if (scratch.data[pos + 1] & 0x80)
			break;
	if (i == 16)
		pos = scratch.data_length - 136;
	memcpy(buffer->data, scratch.data + pos, 8);
	buffer->data_length = 8;
	tcm->lockdown_state_0034 = scratch.data[scratch.data_length - 7] >> 7;
	ret = 0;
out:
	device = syna_request_managed_device();
	if (device && scratch.data)
		devm_kfree(device, scratch.data);
	return ret;
}

/* Dispatch the stock flash area IDs and restore the initial firmware mode. */
int syna_tcm_read_flash_area(struct tcm_dev *tcm, int area,
			       struct tcm_buffer *buffer, unsigned int delay)
{
	struct tcm_flash_access access = {};
	u32 address, size;
	u8 initial_mode;
	int ret;

	if (!tcm || !buffer)
		return -241;
	initial_mode = tcm->firmware_mode;
	if (initial_mode != 11) {
		ret = syna_tcm_set_up_flash_access(tcm, &access, delay,
				delay ? tcm->timing_01e8 : 0);
		if (ret < 0)
			return ret;
	}

	switch (area) {
	case 3:
		address = get_unaligned_le16(tcm->application_info.app_config_start_write_block) *
			  access.write_block_size;
		size = get_unaligned_le16(tcm->application_info.app_config_size);
		if (tcm->firmware_mode == 1 || !address || !size) {
			ret = -241;
			break;
		}
		if (!buffer->data && buffer->buf_size >= size) {
			ret = -EINVAL;
			break;
		}
		ret = syna_tcm_buf_alloc_impl(buffer, size);
		if (ret < 0)
			break;
		if (!buffer->data) {
			ret = -EINVAL;
			break;
		}
		ret = syna_tcm_read_flash(tcm, address, buffer->data, size, delay);
		if (ret >= 0) {
			buffer->data_length = size;
			ret = 0;
		}
		break;
	case 6:
		ret = syna_tcm_read_flash_boot_config(tcm, &access, buffer, delay);
		break;
	case 21:
		ret = syna_tcm_read_flash_boot_cs_config(tcm, &access, buffer, 0, 0, delay);
		break;
	case 22:
		ret = read_lockdown(tcm, &access, buffer, delay);
		break;
	case 23:
		ret = syna_tcm_read_flash_mtp_config(tcm, &access, buffer, 0, 0, delay);
		break;
	default:
		ret = -241;
		break;
	}

	if (initial_mode == 1)
		syna_tcm_switch_fw_mode(tcm, 1, delay);
	syna_request_managed_device();
	return ret < 0 ? ret : 0;
}
