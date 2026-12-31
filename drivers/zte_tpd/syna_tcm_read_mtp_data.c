// SPDX-License-Identifier: GPL-2.0-only
#include "syna_tcm_read_data_impl.h"

int syna_tcm_read_mtp_data(struct tcm_dev *tcm, char *data,
			   unsigned int length, unsigned int offset,
			   unsigned int delay_mode)
{
	return syna_tcm_read_data_impl(tcm, data, length, offset, delay_mode, true);
}
