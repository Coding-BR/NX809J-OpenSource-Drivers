// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

/* Construct and send flash chunks. Offline tests replace the transport. */
int syna_tcm_write_flash(struct tcm_dev *tcm, struct tcm_flash_access *access,
			 unsigned int address, const void *data,
			 unsigned int length, unsigned int delay_mode)
{
	struct tcm_buffer *buffer;
	struct device *device;
	u32 block, maximum, sent = 0;
	int ret = 0;

	if (!tcm || !access)
		return -241;
	block = access->write_block_size;
	if (!block)
		return -EINVAL;
	buffer = &access->buffer;
	mutex_lock((struct mutex *)buffer->mutex);
	buffer->lock_depth++;
	if (!length)
		goto done;
	maximum = access->max_write_payload_size / block * block;
	if (!data || !maximum || maximum > INT_MAX - 2 ||
	    length > U32_MAX - address || !tcm->write_message) {
		ret = -EINVAL;
		goto done;
	}
	while (sent < length) {
		u32 chunk = min(maximum, length - sent);
		u32 needed = chunk + 2;
		u32 delay = delay_mode ? DIV_ROUND_UP(chunk, block) * delay_mode / 1000 : 0;

		if (buffer->buf_size < needed) {
			if (buffer->data) {
				device = syna_request_managed_device();
				if (!device) {
					ret = -243;
					goto done;
				}
				devm_kfree(device, buffer->data);
				buffer->data = NULL;
			}
			device = syna_request_managed_device();
			if (!device) {
				buffer->buf_size = 0;
				ret = -243;
				goto done;
			}
			buffer->data = devm_kmalloc(device, needed, GFP_KERNEL);
			if (!buffer->data) {
				buffer->buf_size = 0;
				ret = -243;
				goto done;
			}
			buffer->buf_size = needed;
		}
		if (!buffer->data) {
			ret = -EINVAL;
			goto done;
		}
		memset(buffer->data, 0, buffer->buf_size);
		buffer->data_length = 0;
		put_unaligned_le16((address + sent) / block, buffer->data);
		memcpy(buffer->data + 2, (const u8 *)data + sent, chunk);
		if (!delay) {
			if (!tcm->transport) {
				ret = -EINVAL;
				goto done;
			}
			if (!(tcm->transport->flags & 1))
				delay = tcm->command_delay_ms;
		}
		ret = tcm->write_message(tcm, 18, buffer->data, needed, NULL, delay);
		if (ret < 0)
			goto done;
		sent += chunk;
		access->transferred_90 += chunk;
	}
	ret = 0;
done:
	buffer->lock_depth--;
	mutex_unlock((struct mutex *)buffer->mutex);
	return ret;
}
