// SPDX-License-Identifier: GPL-2.0-only
/* Buffer reset behavior observed in the NX809J richtap_clean_buf. */
static noinline void richtap_clean_buf(struct aw_haptic *aw_haptic)
{
	struct mmap_buf_format *buf = aw_haptic->start_buf;
	int i;

	for (i = 0; i < RICHTAP_MMAP_BUF_SUM; i++) {
		memset(buf->data, 0, sizeof(buf->data));
		buf->status = MMAP_BUF_DATA_INVALID;
		buf = buf->kernel_next;
	}
}
