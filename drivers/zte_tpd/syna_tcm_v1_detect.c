// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"
#include "syna_tcm_buf_alloc_impl.h"
#include "syna_tcm_buf_unlock_impl.h"

extern int syna_tcm_v1_parse_idinfo(struct tcm_dev *tcm, const void *data,
				     unsigned int capacity, unsigned int length);

int syna_tcm_v1_detect(struct tcm_dev *tcm, bool quick_setup, bool reinit)
{
	struct tcm_buffer *buf;
	struct tcm_hw_platform *platform;
	u8 *data, code = 0;
	u32 size, position;
	int ret;

	if (!tcm)
		return -241;
	if (quick_setup)
		goto set_callbacks;

	buf = &tcm->message_buf;
	mutex_lock((struct mutex *)tcm->rw_mutex);
	syna_tcm_buf_lock(buf);
	ret = syna_tcm_buf_alloc_impl(buf, 54);
	if (ret < 0)
		goto unlock;
	platform = (struct tcm_hw_platform *)tcm->transport;
	if (!platform) {
		ret = -241;
		goto unlock;
	}
	if (!platform->read) {
		ret = -245;
		goto unlock;
	}
	data = buf->data;
	ret = platform->read(platform, data, 54);
	if (ret < 0)
		goto unlock;
	syna_tcm_buf_unlock_impl(buf);
	mutex_unlock((struct mutex *)tcm->rw_mutex);
	if (data[0] != 0xa5)
		return -245;

	if (tcm->prediction_flag == 1 && tcm->continuation_size) {
		syna_tcm_buf_lock(buf);
		size = tcm->continuation_size;
		position = size + 5;
		if (buf->buf_size > position) {
			tcm->prediction_marker = get_unaligned_le16(buf->data + position);
			if (tcm->marker_byte_enabled == 1 &&
			    buf->buf_size >= size + 7)
				tcm->marker_byte = buf->data[size + 7];
			syna_tcm_buf_unlock(buf);
		}
		/* Stock retains the lock when the size check fails. */
	}
	if (tcm->prediction_marker == 0x5a5a)
		tcm->prediction_flag = 0;
	if (tcm->marker_byte == 0x5a)
		tcm->marker_byte_enabled = 0;

	if (data[1] != 0x10 &&
	    syna_tcm_v1_write_message(tcm, reinit ? 4 : 2, NULL, 0,
				      &code, tcm->timing_01ec) < 0)
		return -242;
	if (!tcm->firmware_mode) {
		syna_tcm_buf_lock(buf);
		ret = syna_tcm_v1_parse_idinfo(tcm, data + 4, 52, 48);
		syna_tcm_buf_unlock(buf);
		if (ret < 0)
			return -242;
	}
	if (syna_tcm_v1_check_max_rw_size(tcm) < 0)
		return -242;

set_callbacks:
	tcm->read_message = syna_tcm_v1_read_message;
	tcm->write_message = syna_tcm_v1_write_message;
	tcm->terminate = syna_tcm_v1_terminate;
	tcm->set_up_max_rw_size = syna_tcm_v1_set_up_max_rw_size;
	tcm->check_max_rw_size = syna_tcm_v1_check_max_rw_size;
	tcm->predict_reading_offset = 0;
	*((u8 *)&tcm->detection_state) = 1;
	return 0;

unlock:
	syna_tcm_buf_unlock_impl(buf);
	mutex_unlock((struct mutex *)tcm->rw_mutex);
	return ret;
}
