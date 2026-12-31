// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_tcm_set_up_flash_access(struct tcm_dev *, struct tcm_flash_access *,
				       unsigned int, unsigned int);
extern int syna_tcm_read_flash_boot_config(struct tcm_dev *, struct tcm_flash_access *,
					   struct tcm_buffer *, unsigned int);
extern int syna_tcm_write_flash(struct tcm_dev *, struct tcm_flash_access *,
				unsigned int, const void *, unsigned int, unsigned int);

static void release_cs_buffer(struct tcm_buffer *buffer)
{
	struct device *device = syna_request_managed_device();

	if (device && buffer->data)
		devm_kfree(device, buffer->data);
}

/* The candidate is tested with an emulated flash buffer only. */
int syna_tcm_update_cs_config(struct tcm_dev *tcm, char *data, unsigned int length,
			      unsigned int offset, unsigned int delay_mode)
{
	struct tcm_flash_access access = {};
	struct tcm_buffer config = {};
	u32 timeout, delay, block, boundary, pos, size, i;
	int ret;

	if (!tcm || !data || !length)
		return -241;
	timeout = delay_mode ? tcm->command_delay_ms : 0;
	delay = delay_mode ? tcm->timing_01e8 : 0;
	mutex_init((struct mutex *)access.buffer.mutex);
	mutex_init((struct mutex *)config.mutex);
	tcm->flash_update_flag_0388 = 1;
	ret = syna_tcm_set_up_flash_access(tcm, &access, timeout, delay);
	if (ret < 0)
		goto done;
	ret = syna_tcm_read_flash_boot_config(tcm, &access, &config, timeout);
	if (ret < 0)
		goto done;
	block = access.write_block_size;
	if (!config.data || config.data_length < 136 ||
	    config.data_length > config.buf_size || !block ||
	    length > U32_MAX - (block - 1) || offset > U32_MAX - (block - 1)) {
		ret = -EINVAL;
		goto done;
	}

	/* Locate the boundary of the final records, in eight-byte steps. */
	boundary = config.data_length - 136;
	for (i = 128; i; i -= 8) {
		u32 end = config.data_length - 136 + i;

		if ((config.data[end + 1] & 0x80) && !(config.data[end - 7] & 0x80)) {
			boundary = end;
			break;
		}
	}
	pos = offset ? ((offset + block - 1) / block) * block : 0;
	size = ((length + block - 1) / block) * block;
	if (!size || pos > boundary || size > boundary - pos) {
		ret = -ENOSPC;
		goto done;
	}
	for (;;) {
		for (i = 0; i < block && !config.data[pos + i]; i++)
			;
		if (i == block)
			break;
		if (block > boundary - pos || size > boundary - (pos + block)) {
			ret = -ENOSPC;
			goto done;
		}
		pos += block;
	}
	if (pos > U32_MAX - access.boot_config_start) {
		ret = -EINVAL;
		goto done;
	}
	memcpy(config.data + pos, data, length);
	ret = syna_tcm_write_flash(tcm, &access, access.boot_config_start + pos,
				   config.data + pos, size, delay_mode);
	if (ret >= 0)
		ret = size;
done:
	if (tcm->firmware_mode == 11)
		syna_tcm_switch_fw_mode(tcm, 1, delay);
	tcm->flash_update_flag_0388 = 0;
	release_cs_buffer(&config);
	release_cs_buffer(&access.buffer);
	return ret;
}
