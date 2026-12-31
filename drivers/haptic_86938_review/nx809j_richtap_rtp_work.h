// SPDX-License-Identifier: GPL-2.0-only
/* Offline RichTap playback worker. Field meanings are inferred from the stock ELF. */
static __used noinline void richtap_rtp_work(struct work_struct *work)
{
	struct aw_haptic *aw_haptic =
		container_of(work, struct aw_haptic, haptic_rtp_work);
	unsigned int copied = 0, limit = aw_haptic->ram.base_addr;
	int retry;

	aw_haptic->done_flag = false;
	aw_haptic->richtap_current_buf = aw_haptic->start_buf;
	if (!aw_haptic->rtp_ptr || !aw_haptic->start_buf || !limit ||
	    limit > RICHTAP_MMAP_BUF_SIZE * RICHTAP_MMAP_BUF_SUM)
		return;

	for (retry = 0; retry <= 30; retry++) {
		struct mmap_buf_format *buf = aw_haptic->richtap_current_buf;

		if (!buf)
			return;
		if (buf->status == MMAP_BUF_DATA_VALID) {
			unsigned int count;

			if (buf->length < 0 || buf->length > RICHTAP_MMAP_BUF_SIZE)
				return;
			count = min_t(unsigned int, buf->length, limit - copied);
			memcpy(aw_haptic->rtp_ptr + copied, buf->data, count);
			if (count < buf->length) {
				copied += count;
				aw_haptic->richtap_buf_offset = count;
				break;
			}
			copied += count;
			buf->status = MMAP_BUF_DATA_INVALID;
			buf->length = 0;
			aw_haptic->richtap_buf_offset = 0;
			aw_haptic->richtap_current_buf = buf->kernel_next;
		} else if (buf->status == MMAP_BUF_DATA_FINISHED) {
			break;
		} else {
			msleep(1);
		}
		if (copied >= limit)
			break;
	}

	if (!richtap_rtp_start(aw_haptic))
		return;
	aw_haptic->func->set_rtp_data(aw_haptic, aw_haptic->rtp_ptr, copied);
	if (aw_haptic->rtp_routine_on != 1)
		goto stop_rtp;

	aw_haptic->haptic_rtp_mode = true;
	for (;;) {
		if (aw_haptic->func->rtp_get_fifo_afs(aw_haptic) ||
		    aw_haptic->play_mode != AW_RTP_MODE ||
		    !aw_haptic->richtap_current_buf ||
		    aw_haptic->richtap_current_buf->status != MMAP_BUF_DATA_VALID)
			break;
		richtap_update_fifo_data(aw_haptic, limit >> 2);
		if (!(aw_haptic->func->get_glb_state(aw_haptic) & 0x0f))
			break;
		cpu_relax();
	}
	aw_haptic->func->irq_clear(aw_haptic);
	aw_haptic->func->set_rtp_aei(aw_haptic, true);
	aw_haptic->haptic_rtp_mode = true;
	return;

stop_rtp:
	aw_haptic->func->set_rtp_aei(aw_haptic, true);
	aw_haptic->func->irq_clear(aw_haptic);
	aw_haptic->haptic_rtp_mode = true;
}
