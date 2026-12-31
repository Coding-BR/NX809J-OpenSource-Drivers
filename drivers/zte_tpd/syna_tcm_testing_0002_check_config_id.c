// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

bool syna_tcm_testing_0002_check_config_id(const u8 *firmware,
					 const u8 *limit, int size)
{
	u32 index = 0;

	if (!firmware || !limit)
		return false;
	if (size < 0)
		return true;
	do {
		if (firmware[(s32)index] != limit[(s32)index]) {
			printk("\0013[error] %s: Config ID mismatched, FW: %s (limit: %s)\n",
			       "syna_tcm_testing_0002_check_config_id", firmware, limit);
			return false;
		}
		index++;
	} while ((s32)index <= size);
	return true;
}
