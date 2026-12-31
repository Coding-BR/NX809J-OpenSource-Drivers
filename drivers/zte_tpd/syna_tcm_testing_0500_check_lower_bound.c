// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include <linux/unaligned.h>

bool syna_tcm_testing_0500_check_lower_bound(void *data, void *limit,
				int column, int row)
{
	u16 value = (u16)get_unaligned_le16(data);
	u16 threshold = (u16)get_unaligned_le16(limit);

	if (value < threshold)
		printk("\0013[error] %s: Fail on (rows:%2d,cols:%2d)=%5d, limit(lower bound):%4d\n",
		       "syna_tcm_testing_0500_check_lower_bound", row, column, value, threshold);
	return value >= threshold;
}
