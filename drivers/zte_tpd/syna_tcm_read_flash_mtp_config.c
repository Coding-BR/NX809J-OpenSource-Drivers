// SPDX-License-Identifier: GPL-2.0-only
#include "syna_tcm_buf_alloc_impl.h"

extern int syna_tcm_read_flash(struct tcm_dev *, unsigned int, void *,
			       unsigned int, unsigned int);

int syna_tcm_read_flash_mtp_config(struct tcm_dev *tcm,
				    struct tcm_flash_access *access,
				    struct tcm_buffer *buffer, unsigned int size,
				    unsigned int offset, unsigned int delay)
{
	int ret;

	if (!tcm || !access || !buffer || tcm->firmware_mode == 1 ||
	    !access->boot_info || *(const u8 *)access->boot_info != 3)
		return -241;
	if (!size)
		size = access->erase_page_size;
	if (buffer->buf_size < size) {
		if (size > INT_MAX) {
			struct device *device;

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
		ret = syna_tcm_buf_alloc_impl(buffer, size);
		if (ret < 0)
			return ret;
	} else {
		if (!buffer->data && buffer->buf_size)
			return -EINVAL;
		if (buffer->buf_size)
			memset(buffer->data, 0, buffer->buf_size);
		buffer->data_length = 0;
	}
	ret = syna_tcm_read_flash(tcm, access->v3_page_size + offset,
				  buffer->data, size, delay);
	if (ret >= 0)
		buffer->data_length = size;
	return ret;
}
