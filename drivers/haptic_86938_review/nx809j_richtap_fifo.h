// SPDX-License-Identifier: GPL-2.0-only
/* Offline RichTap FIFO reconstruction. Bounds are checked before copying. */
static __used noinline void richtap_update_fifo_data(struct aw_haptic *aw_haptic,
						    unsigned int length)
{
	unsigned int copied = 0;
	int retries = 3;

	if (!aw_haptic->rtp_ptr ||
	    length > RICHTAP_MMAP_BUF_SIZE * RICHTAP_MMAP_BUF_SUM)
		return;

	while (aw_haptic->richtap_current_buf) {
		struct mmap_buf_format *buf = aw_haptic->richtap_current_buf;
		unsigned int offset = aw_haptic->richtap_buf_offset;
		unsigned int available, remaining = length - copied;

		if (buf->status == MMAP_BUF_DATA_VALID) {
			if (buf->length < 0 || buf->length > RICHTAP_MMAP_BUF_SIZE ||
			    offset > buf->length)
				break;
			available = buf->length - offset;
			if (remaining <= available) {
				memcpy(aw_haptic->rtp_ptr + copied, buf->data + offset, remaining);
				aw_haptic->richtap_buf_offset += remaining;
				copied += remaining;
				break;
			}
			memcpy(aw_haptic->rtp_ptr + copied, buf->data + offset, available);
			copied += available;
			buf->status = MMAP_BUF_DATA_INVALID;
			buf->length = 0;
			aw_haptic->richtap_buf_offset = 0;
			aw_haptic->richtap_current_buf = buf->kernel_next;
		} else if (buf->status == MMAP_BUF_DATA_FINISHED) {
			break;
		} else {
			if (!retries) {
				pr_info("richtap_update_fifo_data: invalid data\n");
				break;
			}
			usleep_range(1000, 1000);
			retries--;
		}
		if (copied == length || !aw_haptic->haptic_rtp_mode)
			break;
	}

	aw_haptic->func->set_rtp_data(aw_haptic, aw_haptic->rtp_ptr, copied);
}
