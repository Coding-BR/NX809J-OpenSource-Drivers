// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

bool syna_tcm_testing_0001_check_device_id(const char *firmware,
					  const char *limit, size_t length)
{
	s32 remaining = (s32)(16U - (u32)length);
	u32 index = 0;
	u8 first;

	if (!firmware || !limit)
		return false;
	if (remaining < 0)
		goto mismatch;
	first = *limit;
	do {
		const char *candidate = firmware + (s32)index;

		if ((u8)*candidate == first && !strncmp(candidate, limit, (u32)length))
			return true;
		index++;
	} while ((s32)index <= remaining);
mismatch:
	printk("\0013[error] %s: Device ID mismatched, FW: %s (limit: %s)\n",
	       "syna_tcm_testing_0001_check_device_id", firmware, limit);
	return false;
}
