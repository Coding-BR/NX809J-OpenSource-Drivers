// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* Read flash in protocol-sized chunks. The wire address and size are in
 * two-byte units. Keep the stock address progression for each chunk.
 */
int syna_tcm_read_flash(struct tcm_dev *tcm, unsigned int address, void *output,
			unsigned int length, unsigned int delay_mode)
{
	u32 limit = length, chunks, offset = 0;
	u8 *destination = output;
	int ret;

	if (!output || !address || !length)
		return -241;

	if (tcm->reserved_0008 == 2 && tcm->max_read_size < length)
		limit = tcm->max_read_size - 6;

	if (!limit)
		chunks = 1;
	else
		chunks = max_t(u32, 1, (length + limit - 1) / limit);

	do {
		u32 size = min(length - offset, limit);
		u32 delay = delay_mode ? ((size >> 1) * delay_mode) / 1000 : 0;
		u8 payload[6];

		address += offset;
		payload[0] = address >> 1;
		payload[1] = address >> 9;
		payload[2] = address >> 17;
		payload[3] = address >> 25;
		payload[4] = size >> 1;
		payload[5] = size >> 9;

		if (!delay && !(tcm->transport->flags & 1))
			delay = tcm->command_delay_ms;

		ret = tcm->write_message(tcm, 19, payload, sizeof(payload), NULL, delay);
		if (ret < 0)
			return ret;
		if (tcm->resp_buf.data_length != size)
			return -241;
		if (!((unsigned long)destination + offset) || !tcm->resp_buf.data)
			return -22;
		if (size > length || size > tcm->resp_buf.buf_size)
			return -22;

		memcpy(destination + offset, tcm->resp_buf.data, size);
		offset += tcm->resp_buf.data_length;
	} while (--chunks);

	return 0;
}
