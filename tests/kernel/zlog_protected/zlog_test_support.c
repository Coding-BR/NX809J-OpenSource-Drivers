// SPDX-License-Identifier: GPL-2.0-only
/* Isolated QEMU substitute for the external log writer. */
#include <linux/module.h>
#include <linux/string.h>

static unsigned int valid_writes;
module_param(valid_writes, uint, 0444);
static int fail_index = -1;
module_param(fail_index, int, 0644);

bool zlog_test_fail_alloc(unsigned int index)
{
	int target = READ_ONCE(fail_index);

	return target >= 0 && index == (unsigned int)target;
}
EXPORT_SYMBOL_GPL(zlog_test_fail_alloc);

ssize_t zlog_write_internal(const char *buffer, size_t count)
{
	/* The provider serializes report work on a single-active workqueue. */
	if (strnstr(buffer, "CONTENT:", count) && strnstr(buffer, "test_dev_", count))
		WRITE_ONCE(valid_writes, READ_ONCE(valid_writes) + 1);
	return count;
}
EXPORT_SYMBOL_GPL(zlog_write_internal);
MODULE_LICENSE("GPL");
