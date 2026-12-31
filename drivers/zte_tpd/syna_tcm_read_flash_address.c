// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_tcm_set_up_flash_access(struct tcm_dev *,
				       struct tcm_flash_access *, unsigned int,
				       unsigned int);
extern int syna_tcm_read_flash(struct tcm_dev *, unsigned int, void *,
			       unsigned int, unsigned int);

/* Read a raw flash address into a caller-owned buffer. */
int syna_tcm_read_flash_address(struct tcm_dev *tcm, unsigned int address,
				unsigned int length, struct tcm_buffer *buffer,
				unsigned int delay_mode)
{
	struct tcm_flash_access access = {};
	struct tcm_buffer scratch = {};
	struct device *device;
	u8 initial_mode;
	int ret = 0;

	if (!tcm || !buffer)
		return -241;
	initial_mode = tcm->firmware_mode;
	if (initial_mode != 11) {
		ret = syna_tcm_set_up_flash_access(tcm, &access, delay_mode,
				delay_mode ? tcm->timing_01e8 : 0);
		if (ret < 0)
			return ret;
	}
	mutex_init((struct mutex *)scratch.mutex);
	if (!length)
		goto out;

	if (buffer->buf_size < length) {
		if (buffer->data) {
			device = syna_request_managed_device();
			if (device)
				devm_kfree(device, buffer->data);
		}
		device = syna_request_managed_device();
		buffer->data = NULL;
		if (device && (int)length > 0)
			buffer->data = devm_kmalloc(device, length, GFP_KERNEL | __GFP_ZERO);
		if (!buffer->data) {
			buffer->buf_size = 0;
			buffer->data_length = 0;
			ret = -243;
			goto out;
		}
		buffer->buf_size = length;
	}
	if (!buffer->data) {
		ret = -EINVAL;
		goto out;
	}
	memset(buffer->data, 0, buffer->buf_size);
	buffer->data_length = 0;
	ret = syna_tcm_read_flash(tcm, address, buffer->data, length, delay_mode);
	if (ret >= 0) {
		buffer->data_length = length;
		ret = 0;
	}
out:
	if (initial_mode == 1)
		syna_tcm_switch_fw_mode(tcm, 1, delay_mode);
	/* The stock scratch buffer is empty on this path. */
	syna_request_managed_device();
	return ret;
}
