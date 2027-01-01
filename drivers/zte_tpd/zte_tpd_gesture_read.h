// SPDX-License-Identifier: GPL-2.0-only
#ifndef ZTE_TPD_GESTURE_READ_H
#define ZTE_TPD_GESTURE_READ_H

#include "defs.h"

/* Proc readers refresh the cached value once, at offset zero. */
#define ZTP_DEFINE_FORMATTED_READ(name, callback, field, format, limit)       \
ssize_t name(struct file *file, char __user *buffer, size_t count, loff_t *pos) \
{                                                                            \
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;               \
	char text[32] = { 0 };                                                \
	int length;                                                           \
                                                                              \
	if (*pos)                                                             \
		return 0;                                                     \
	if (dev->callback)                                                    \
		dev->callback(dev);                                          \
	pr_info("%s: %u\n", __func__, dev->field);                            \
	length = snprintf(text, limit, format, dev->field);                    \
	return simple_read_from_buffer(buffer, count, pos, text, length);      \
}

#define ZTP_DEFINE_GESTURE_READ(name, callback, field) \
	ZTP_DEFINE_FORMATTED_READ(name, callback, field, "%u\n", 10)

#endif
