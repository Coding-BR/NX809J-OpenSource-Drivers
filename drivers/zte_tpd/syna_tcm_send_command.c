// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* The function-base unit supplies the stock-local buffer-copy implementation. */
int syna_tcm_send_command(struct tcm_dev *tcm, u8 command, u8 *payload,
			  u32 length, u8 *code, struct tcm_buffer *response,
			  u32 delay)
{
	u8 status = 0;
	int ret, copy_ret;
	struct tcm_buffer *source = NULL;

	if (!tcm || !tcm->write_message || (!delay && !tcm->transport))
		return -241;
	if (!delay && !(tcm->transport->flags & 1))
		delay = tcm->command_delay_ms;

	ret = tcm->write_message(tcm, command, payload, length, &status, delay);
	if (code)
		*code = status;
	if (!response)
		return ret;

	if (status >= 16 && status <= 254)
		source = &tcm->report_buf;
	else if (status >= 1 && status <= 15)
		source = &tcm->resp_buf;
	if (source && source->data_length) {
		copy_ret = syna_tcm_buf_copy_2(response, source);
		if (copy_ret < 0)
			return -243;
	}
	return ret;
}
