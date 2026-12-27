// SPDX-License-Identifier: GPL-2.0-only
#include <linux/module.h>

static int __init q6_dlkm_init(void)
{
	return 0;
}

static void __exit q6_dlkm_exit(void)
{
}

module_init(q6_dlkm_init);
module_exit(q6_dlkm_exit);
MODULE_DESCRIPTION("Q6 module");
MODULE_LICENSE("GPL v2");
