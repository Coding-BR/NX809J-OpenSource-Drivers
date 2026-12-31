// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

bool syna_tcm_testing_0100_check_data(void *data, void *limit, int column, int row)
{
	u8 actual = READ_ONCE(*(u8 *)data);
	u8 expected = READ_ONCE(*(u8 *)limit);
	u32 index = (u32)column << 3;
	bool ok = true;
	unsigned int bit;

	for (bit = 0; bit < 8; bit++) {
		u8 a = (actual >> bit) & 1;
		u8 b = (expected >> bit) & 1;

		if (a == b)
			continue;
		printk("\0013[error] %s: Fail on TRX-%03d (data:%X, limit:%X)\n",
		       "syna_tcm_testing_0100_check_data", index | bit, a, b);
		ok = false;
		if (bit != 7)
			expected = READ_ONCE(*(u8 *)limit);
	}
	return ok;
}
