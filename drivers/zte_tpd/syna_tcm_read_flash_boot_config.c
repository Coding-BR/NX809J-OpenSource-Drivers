// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

extern void *syna_pal_mem_alloc(int size);
extern void syna_pal_mem_free(void *ptr);
extern int syna_tcm_read_flash(struct tcm_dev *, unsigned int, void *,
			      unsigned int, unsigned int);

int syna_tcm_read_flash_boot_config(struct tcm_dev *tcm,
				    struct tcm_flash_access *access,
				    struct tcm_buffer *buffer, unsigned int delay)
{
	const struct tcm_boot_config_location *location;
	u32 start, blocks, bytes;
	int ret;

	if (!tcm || !access || !buffer || tcm->firmware_mode == 1 ||
	    !access->boot_info)
		return -241;
	if (access->boot_info->version == 1)
		location = &access->boot_info->boot_config_v1;
	else if (access->boot_info->version == 3)
		location = &access->boot_info->boot_config_v3;
	else
		return -241;
	start = get_unaligned_le16(location->start) * access->write_block_size;
	blocks = get_unaligned_le16(location->blocks);
	bytes = blocks * access->write_block_size;
	if (!start || !bytes)
		return -241;
	access->boot_config_start = start;
	access->boot_config_blocks = blocks;
	if (buffer->buf_size < bytes) {
		if (buffer->data)
			syna_pal_mem_free(buffer->data);
		buffer->data = syna_pal_mem_alloc(bytes);
		if (!buffer->data) {
			buffer->buf_size = 0;
			buffer->data_length = 0;
			return -243;
		}
		buffer->buf_size = bytes;
	}
	if (!buffer->data)
		return -EINVAL;
	memset(buffer->data, 0, buffer->buf_size);
	buffer->data_length = 0;
	ret = syna_tcm_read_flash(tcm, start, buffer->data, bytes, delay);
	if (ret >= 0)
		buffer->data_length = bytes;
	return ret;
}
