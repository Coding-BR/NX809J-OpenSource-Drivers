// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

extern int syna_tcm_check_flash_block(struct tcm_dev *, const struct tcm_flash_access *,
				     const struct tcm_partition_view *);
extern int syna_tcm_write_flash(struct tcm_dev *, struct tcm_flash_access *,
				unsigned int, const void *, unsigned int, unsigned int);

static __always_inline int erase_partition(struct tcm_dev *tcm,
					   struct tcm_flash_access *access,
					   const struct tcm_partition_view *part,
					   u32 delay_mode)
{
	u32 page = access->erase_page_size, first, count, delay;
	u8 payload[4] = {};
	u32 length;

	if (!page || !part->size || part->start % page)
		return -241;
	first = part->start / page;
	count = DIV_ROUND_UP(part->size, page);
	if ((first | count) >= 0x100) {
		put_unaligned_le16(first, payload);
		put_unaligned_le16(count, payload + 2);
		length = 4;
	} else {
		payload[0] = first;
		payload[1] = count;
		length = 2;
	}
	delay = count * delay_mode;
	if (!delay) {
		if (!tcm->transport)
			return -EINVAL;
		if (!(tcm->transport->flags & 1))
			delay = tcm->command_delay_ms;
	}
	if (!tcm->write_message)
		return -EINVAL;
	return tcm->write_message(tcm, 17, payload, length, NULL, delay);
}

static __always_inline int write_optimized(struct tcm_dev *tcm,
					    struct tcm_flash_access *access,
					    const struct tcm_partition_view *part,
					    u32 delay_mode)
{
	struct tcm_buffer *buffer = &access->buffer;
	u32 block = access->write_block_size, maximum, sent = 0, total;
	int ret = 0;

	if (!(access->feature_88 & 1))
		return -241;
	maximum = access->max_write_payload_size / block * block;
	if (!maximum || maximum > INT_MAX - 6 || !part->data ||
	    part->size > U32_MAX - part->start || !tcm->write_message)
		return -EINVAL;
	total = DIV_ROUND_UP(part->size, block) + part->start / block;
	mutex_lock((struct mutex *)buffer->mutex);
	buffer->lock_depth++;
	while (sent < part->size) {
		u32 chunk = min(maximum, part->size - sent);
		u32 needed = chunk + 6;
		u32 delay = delay_mode ? DIV_ROUND_UP(chunk, block) * delay_mode / 1000 : 0;
		struct device *device;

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
		buffer->data[0] = !sent;
		put_unaligned_le16((part->start + sent) / block, buffer->data + 2);
		put_unaligned_le16(total, buffer->data + 4);
		memcpy(buffer->data + 6, part->data + sent, chunk);
		if (!delay) {
			if (!tcm->transport) {
				ret = -EINVAL;
				goto done;
			}
			if (!(tcm->transport->flags & 1))
				delay = tcm->command_delay_ms;
		}
		ret = tcm->write_message(tcm, 254, buffer->data, needed, NULL, delay);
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

/* Coordinate the stock erase/write paths. Hardware is mocked in offline tests. */
int syna_tcm_update_flash_block(struct tcm_dev *tcm, struct tcm_flash_access *access,
			       const struct tcm_partition_view *part,
			       unsigned int erase_delay, unsigned int write_delay,
			       unsigned int optimized)
{
	int ret;

	if (!tcm || !access || !part)
		return -241;
	ret = syna_tcm_check_flash_block(tcm, access, part);
	if (ret <= 0)
		return ret;
	if (!(optimized & 1)) {
		ret = erase_partition(tcm, access, part, erase_delay);
		if (ret < 0)
			return ret;
	}
	if (!part->size)
		return 0;
	if (!access->write_block_size || part->start % access->write_block_size)
		return -241;
	if (optimized & 1)
		return write_optimized(tcm, access, part, write_delay);
	ret = syna_tcm_write_flash(tcm, access, part->start, part->data,
				   part->size, write_delay);
	return ret < 0 ? ret : 0;
}
