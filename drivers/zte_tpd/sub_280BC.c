// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_tcm_send_command(struct tcm_dev *, u8, u8 *, u32, u8 *,
				 struct tcm_buffer *, u32);

int sub_280BC(struct tcm_dev *tcm, u8 command, u8 *payload, u32 length,
	      u8 *code, struct tcm_buffer *response, u32 delay)
{
	return syna_tcm_send_command(tcm, command, payload, length, code,
				     response, delay);
}
