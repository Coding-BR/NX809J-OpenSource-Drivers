// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

#define TCM_V1_INVALID 241
#define TCM_V1_MESSAGE 242
#define TCM_V1_ALLOC 243
#define TCM_V1_TIMEOUT 244
#define TCM_V1_WRITE 245

/* Match the v1 CRC calculation, including the command and length bytes. */
static u16 syna_tcm_v1_write_crc(u8 command, const u8 *payload, u32 length)
{
	u16 first = syna_tcm_crc16_crc16_table[(u8)~command];
	u16 second = syna_tcm_crc16_crc16_table[(u8)length ^ ((~first & 0xff00) >> 8)];
	u16 crc = syna_tcm_crc16_crc16_table[(u8)((u16)(length ^ (first << 8) ^ second) >> 8)] ^
		  (u16)(second << 8);
	u32 i;

	for (i = 0; i < length; i++)
		crc = syna_tcm_crc16_crc16_table[payload[i] ^ (crc >> 8)] ^ (u16)(crc << 8);
	return crc;
}

static int syna_tcm_v1_write_buffer(struct tcm_buffer *buf, u32 size)
{
	struct device *device;

	if (buf->buf_size < size) {
		if (buf->data) {
			device = syna_request_managed_device();
			if (device)
				devm_kfree(device, buf->data);
		}
		device = syna_request_managed_device();
		buf->data = device && size && size <= INT_MAX ?
			devm_kmalloc(device, size, GFP_KERNEL | __GFP_ZERO) : NULL;
		if (!buf->data) {
			buf->buf_size = 0;
			buf->data_length = 0;
			return -TCM_V1_ALLOC;
		}
		buf->buf_size = size;
	}
	if (!buf->data)
		return -TCM_V1_ALLOC;
	memset(buf->data, 0, buf->buf_size);
	buf->data_length = 0;
	return 0;
}

static int syna_tcm_v1_wait_response(struct tcm_dev *tcm, u32 delay_ms)
{
	u32 elapsed = 0, step, timeout;
	bool pending;
	struct tcm_hw_platform *platform = (void *)tcm->transport;
	int (*wait_irq)(struct tcm_hw_platform *, int);

	do {
		if (delay_ms) {
			msleep(delay_ms);
			step = delay_ms;
		} else {
			timeout = tcm->timing_0208;
			step = timeout >> 2;
			wait_irq = platform ? platform->wait_irq : NULL;
			if (wait_irq)
				wait_irq(platform, timeout);
			else
				wait_for_completion_timeout(&tcm->command_completion,
							    msecs_to_jiffies(timeout));
		}
		if (tcm->command_status == 2)
			return 0;
		elapsed += step;
		pending = false;
		if (tcm->command_status == 1) {
			int result = syna_tcm_v1_read_message(tcm, NULL);

			pending = result < 0 || tcm->command_status == 1;
		}
	} while (pending && elapsed < tcm->timing_0208);

	if (!tcm->command_status)
		return 0;
	return elapsed >= tcm->timing_0208 ? -TCM_V1_TIMEOUT : -TCM_V1_MESSAGE;
}

int syna_tcm_v1_write_message(struct tcm_dev *tcm, u8 command, u8 *payload,
			      u32 length, u8 *response_code, u32 delay_ms)
{
	struct tcm_hw_platform *platform;
	struct tcm_transport_overlay *transport;
	struct tcm_buffer *buf;
	u32 total, chunk, count, index, offset = 0, amount, header, limit, align;
	u16 crc = 0;
	bool use_crc, restore_irq = false, final;
	int ret = 0;

	if (!tcm || !tcm->transport)
		return -TCM_V1_INVALID;
	if ((length && !payload) || length > U32_MAX - 5)
		return -EINVAL;
	if (response_code)
		*response_code = 0xff;

	transport = tcm->transport;
	platform = (void *)transport;
	buf = &tcm->buffer_0288;
	mutex_lock((struct mutex *)tcm->mutex_0318);
	mutex_lock((struct mutex *)tcm->rw_mutex);
	tcm->command_active = 1;
	tcm->command_status = 1;
	tcm->command_completion.done = 0;
	tcm->command_code = command;

	if (delay_ms && platform->enable_irq) {
		mutex_lock((struct mutex *)tcm->mutex_0050);
		restore_irq = platform->enable_irq(platform, false) > 0;
		mutex_unlock((struct mutex *)tcm->mutex_0050);
	}
	use_crc = tcm->prediction_flag == 1;
	if (use_crc)
		crc = syna_tcm_v1_write_crc(command, payload, length);
	total = length + (use_crc ? 5 : 3);
	chunk = tcm->max_write_size ? tcm->max_write_size : total;
	if (transport->chunk_enabled == 1) {
		align = transport->chunk_unit;
		chunk = align ? chunk / align * align : 0;
	}
	if (chunk < 3) {
		ret = -TCM_V1_MESSAGE;
		goto finish;
	}
	count = 1 + (total - 1) / chunk;

	if (buf->lock_depth)
		printk("\0013[error] %s: Buffer access out of balance, %d\n",
		       "syna_tcm_buf_lock", buf->lock_depth);
	mutex_lock((struct mutex *)buf->mutex);
	buf->lock_depth++;

	for (index = 0; index < count; index++) {
		u32 remaining = length - offset;
		u32 written;

		header = index ? 1 : 3;
		amount = remaining <= chunk ? remaining : chunk - header;
		final = index + 1 == count;
		if (final && (transport->chunk_enabled & 1)) {
			limit = transport->chunk_limit;
			if (amount > limit) {
				align = transport->chunk_unit;
				if (!align || amount / align * align < 1) {
					ret = -TCM_V1_MESSAGE;
					break;
				}
				amount = amount / align * align - 1;
				final = amount == remaining;
				if (!final)
					count++;
			}
		}
		ret = syna_tcm_v1_write_buffer(buf, chunk);
		if (ret < 0)
			break;
		if (amount > remaining || header > buf->buf_size ||
		    amount > buf->buf_size - header) {
			ret = -EINVAL;
			break;
		}
		buf->data[0] = index ? 1 : command;
		if (!index)
			put_unaligned_le16((u16)length, buf->data + 1);
		if (amount)
			memcpy(buf->data + header, payload + offset, amount);
		written = header + amount;
		if (final && use_crc) {
			/*
			 * Stock uses the accumulated payload offset for this store.
			 * Reject offsets outside the declared allocation.
			 */
			if (offset > buf->buf_size || buf->buf_size - offset < sizeof(crc) ||
			    written > buf->buf_size - sizeof(crc)) {
				ret = -EINVAL;
				break;
			}
			put_unaligned_le16(crc, buf->data + offset);
			written += sizeof(crc);
		}
		if (!platform->write) {
			ret = -TCM_V1_WRITE;
			break;
		}
		ret = platform->write(platform, buf->data, written);
		if (ret < 0)
			break;
		if (!final && tcm->timing_0210 && tcm->timing_0214)
			usleep_range_state(tcm->timing_0210,
					   max(tcm->timing_0210, tcm->timing_0214),
					   TASK_UNINTERRUPTIBLE);
		offset += amount;
		if (final)
			break;
	}
	if (buf->lock_depth)
		buf->lock_depth--;
	mutex_unlock((struct mutex *)buf->mutex);
	mutex_unlock((struct mutex *)tcm->rw_mutex);
	if (ret >= 0)
		ret = syna_tcm_v1_wait_response(tcm, delay_ms);

finish:
	if (response_code)
		*response_code = tcm->response_code;
	tcm->command_code = 0;
	if (restore_irq && platform->enable_irq) {
		mutex_lock((struct mutex *)tcm->mutex_0050);
		platform->enable_irq(platform, true);
		mutex_unlock((struct mutex *)tcm->mutex_0050);
	}
	tcm->command_status = 0;
	tcm->command_active = 0;
	/* The buffer mutex is not acquired on an invalid chunk. */
	if (chunk < 3)
		mutex_unlock((struct mutex *)tcm->rw_mutex);
	mutex_unlock((struct mutex *)tcm->mutex_0318);
	return ret;
}
