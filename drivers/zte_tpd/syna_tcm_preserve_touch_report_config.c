// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

static void touch_buffer_lock(struct tcm_buffer *buf)
{
	if (buf->lock_depth)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_lock", buf->lock_depth);
	mutex_lock((struct mutex *)buf->mutex);
	buf->lock_depth++;
}

static void touch_buffer_unlock(struct tcm_buffer *buf)
{
	if (buf->lock_depth != 1)
		printk("\0013[error] %s: Buffer access out-of balance, %d\n",
		       "syna_tcm_buf_unlock", buf->lock_depth);
	buf->lock_depth = buf->lock_depth == 1 ? 0 : buf->lock_depth - 1;
	mutex_unlock((struct mutex *)buf->mutex);
}

/* Decode the report configuration's bit widths. Codes 1 and 2 enter
 * a loop, 3 records the object start, and 4 aligns active bit counts.
 */
static int touch_config_bit_counts(struct tcm_dev *tcm, const u8 *data,
				   u32 length)
{
	u32 pos = 0, header = 0, loop = 0, object = 0;
	bool in_loop = false, in_object = false;

	while (pos < length) {
		u8 code = data[pos++];
		u8 width;

		switch (code) {
		case 0:
			in_loop = false;
			in_object = false;
			break;
		case 1:
		case 2:
			in_loop = true;
			break;
		case 3:
			in_loop = false;
			in_object = true;
			tcm->touch_object_offset = pos;
			break;
		case 4:
			if (in_loop)
				loop = (loop + 7) & ~7U;
			if (in_object)
				object = (object + 7) & ~7U;
			break;
		default:
			/* Stock reads a following byte even if it is absent.
			 * Reject a truncated token instead of reading past the buffer.
			 */
			if (pos == length)
				return -EINVAL;
			width = data[pos++];
			if (in_object) {
				object += width;
				if (in_loop)
					loop += width;
			} else if (in_loop) {
				loop += width;
			} else {
				header += width;
			}
			break;
		}
	}
	tcm->touch_header_bits = header;
	tcm->touch_loop_bits = loop;
	tcm->touch_object_bits = object;
	return 0;
}

int syna_tcm_preserve_touch_report_config(struct tcm_dev *tcm, u32 delay_ms)
{
	struct tcm_buffer *dst, *src;
	struct device *device;
	u32 size;
	int ret;

	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_preserve_touch_report_config");
		return -241;
	}
	if (tcm->firmware_mode != 1) {
		printk("\0013[error] %s: Not in application fw mode, mode: %d\n",
		       "syna_tcm_preserve_touch_report_config", tcm->firmware_mode);
		return -241;
	}
	if (!delay_ms) {
		if (!tcm->transport)
			return -241;
		if (!(tcm->transport->flags & 1)) {
			delay_ms = tcm->command_delay_ms;
			printk("\0015[info ] %s: No support of IRQ control, use polling mode instead\n",
			       "syna_tcm_preserve_touch_report_config");
		}
	}
	if (!tcm->write_message)
		return -241;
	ret = tcm->write_message(tcm, 37, NULL, 0, NULL, delay_ms);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to write command CMD_GET_TOUCH_REPORT_CONFIG\n",
		       "syna_tcm_preserve_touch_report_config");
		tcm->touch_config_busy = 0;
		return ret;
	}
	src = &tcm->resp_buf;
	dst = &tcm->buffer_0190;
	if (!src->data || !src->buf_size) {
		if (!src->data)
			printk("\0013[error] %s: resp_buf.buf is null, buf_size is %d, data_length is %d\n",
			       "syna_tcm_preserve_touch_report_config",
			       src->buf_size, src->data_length);
		else
			printk("\0013[error] %s: buf_size is 0,data_length is %d\n",
			       "syna_tcm_preserve_touch_report_config",
			       src->data_length);
		return -241;
	}
	touch_buffer_lock(src);
	touch_buffer_lock(dst);
	tcm->touch_config_busy = 1;
	size = src->data_length;
	if (dst->buf_size < size) {
		if (dst->data) {
			device = syna_request_managed_device();
			if (device)
				devm_kfree(device, dst->data);
			else
				printk("\0013[error] %s: Invalid managed device\n",
				       "syna_pal_mem_free");
		}
		device = syna_request_managed_device();
		dst->data = device && (s32)size > 0 ?
			devm_kmalloc(device, size, GFP_KERNEL | __GFP_ZERO) : NULL;
		if (!dst->data) {
			dst->buf_size = 0;
			dst->data_length = 0;
			printk("\0013[error] %s: Fail to allocate memory (size = %d)\n",
			       "syna_tcm_buf_alloc", size);
			printk("\0013[error] %s: Fail to allocate memory for internal touch_config\n",
			       "syna_tcm_preserve_touch_report_config");
			ret = -243;
			goto unlock;
		}
		dst->buf_size = size;
	}
	if (!dst->data) {
		ret = -EINVAL;
		goto copy_error;
	}
	memset(dst->data, 0, dst->buf_size);
	dst->data_length = 0;
	if (!src->data || size > src->data_length || size > dst->buf_size ||
	    size > src->buf_size) {
		ret = -EINVAL;
		goto copy_error;
	}
	memcpy(dst->data, src->data, size);
	dst->data_length = size;
	touch_buffer_unlock(dst);
	touch_buffer_unlock(src);
	ret = touch_config_bit_counts(tcm, dst->data, size);
	tcm->touch_config_busy = 0;
	return ret;

copy_error:
	printk("\0013[error] %s: Fail to clone touch config\n",
	       "syna_tcm_preserve_touch_report_config");
unlock:
	/* The stock allocation-failure path leaves the destination mutex
	 * locked. Release both buffers so subsequent requests can proceed.
	 */
	touch_buffer_unlock(dst);
	touch_buffer_unlock(src);
	tcm->touch_config_busy = 0;
	return ret;
}
