// SPDX-License-Identifier: GPL-2.0-only
#ifndef ZTE_TPD_PROC_NUMBER_H
#define ZTE_TPD_PROC_NUMBER_H

#include "defs.h"

/* These proc entries accept at most nine bytes and parse with base zero. */
static inline int ztp_parse_proc_number(const char __user *buffer, size_t count,
                                        unsigned int *value, size_t *length)
{
	char text[10] = { 0 };

	*length = min_t(size_t, count, 9);
	if (copy_from_user(text, buffer, *length) || kstrtouint(text, 0, value))
		return -EINVAL;
	return 0;
}

#endif
