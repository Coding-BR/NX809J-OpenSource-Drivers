// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "syna_tcm_buf_alloc_impl.h"

extern int syna_tcm_read_flash_boot_config(struct tcm_dev *,
					  struct tcm_flash_access *,
					  struct tcm_buffer *, unsigned int);
extern int syna_tcm_read_flash(struct tcm_dev *, unsigned int, void *,
			       unsigned int, unsigned int);

static __always_inline int cs_buffer_alloc(struct tcm_buffer *buffer, u32 size)
{
	struct device *device;

	if (size <= INT_MAX || buffer->buf_size >= size)
		return syna_tcm_buf_alloc_impl(buffer, size);
	if (buffer->data) {
		device = syna_request_managed_device();
		if (device)
			devm_kfree(device, buffer->data);
	}
	syna_request_managed_device();
	buffer->data = NULL;
	buffer->buf_size = 0;
	buffer->data_length = 0;
	return -243;
}

/* Read a CS range or the prefix preceding the latest boot record. */
int syna_tcm_read_flash_boot_cs_config(struct tcm_dev *tcm,
				       struct tcm_flash_access *access,
				       struct tcm_buffer *buffer, unsigned int size,
				       unsigned int offset, unsigned int delay)
{
	struct tcm_buffer scratch = {};
	struct device *device;
	const u8 *info;
	u32 copy_size = size, address = 0;
	int ret;

	if (!tcm || !access || !buffer || tcm->firmware_mode == 1 ||
	    !access->boot_info)
		return -241;
	info = (const u8 *)access->boot_info;
	if (info[0] != 1 && info[0] != 3)
		return -241;
	mutex_init((struct mutex *)scratch.mutex);
	if (!size) {
		ret = syna_tcm_read_flash_boot_config(tcm, access, &scratch, delay);
		if (ret < 0)
			goto out;
		if (!scratch.data || scratch.data_length < 136) {
			ret = -EINVAL;
			goto out;
		}
		copy_size = scratch.data_length;
	} else {
		address = get_unaligned_le16(info + (info[0] == 1 ? 12 : 16)) *
			  access->write_block_size + offset;
		ret = cs_buffer_alloc(&scratch, size);
		if (ret < 0)
			goto out;
	}
	if (buffer->buf_size < copy_size) {
		ret = cs_buffer_alloc(buffer, copy_size);
		if (ret < 0)
			goto out;
	} else {
		if (!buffer->data) {
			ret = -EINVAL;
			goto out;
		}
		memset(buffer->data, 0, buffer->buf_size);
		buffer->data_length = 0;
	}
	if (size) {
		ret = syna_tcm_read_flash(tcm, address, scratch.data, size, delay);
		if (ret < 0)
			goto out;
	} else {
		u32 step;

		copy_size = scratch.data_length - 136;
		for (step = 128; step; step -= 8) {
			u32 pos = scratch.data_length + step - 136;

			if ((scratch.data[pos + 1] & 0x80) &&
			    !(scratch.data[pos - 7] & 0x80)) {
				copy_size = pos;
				break;
			}
		}
	}
	memcpy(buffer->data, scratch.data, copy_size);
	buffer->data_length = copy_size;
	ret = 0;
out:
	device = syna_request_managed_device();
	if (device && scratch.data)
		devm_kfree(device, scratch.data);
	return ret;
}
