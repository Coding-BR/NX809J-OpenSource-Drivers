// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include "syna_tcm_testing_frame_impl.h"

bool syna_tcm_testing_check_frame_data_0(u8 *data, size_t size, u32 rows,
		int columns, syna_testing_frame_check_fn check, const void *limit,
		size_t limit_size)
{
	return syna_testing_frame_impl(data, size, rows, columns, check, limit,
				       limit_size);
}
