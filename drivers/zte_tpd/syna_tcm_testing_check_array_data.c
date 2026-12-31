// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

bool syna_tcm_testing_check_array_data(u8 *data, size_t data_size,
				       u8 *limit, size_t limit_size)
{
	u32 count, i;
	bool ok = true;

	if (!data || !limit) {
		printk("\0013[error] %s: Invalid parameters to check frame data\n",
		       "syna_tcm_testing_check_array_data");
		return false;
	}
	if ((s32)(u32)data_size < 1)
		return true;
	count = data_size & 0x7fffffff;
	for (i = 0; i < count; i++)
		ok &= syna_tcm_testing_0100_check_data(data + i,
				limit + (limit_size >= data_size ? i : 0), i, 0);
	return ok;
}
