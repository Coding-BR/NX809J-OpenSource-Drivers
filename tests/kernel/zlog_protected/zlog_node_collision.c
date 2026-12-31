// SPDX-License-Identifier: GPL-2.0-only
/* Reserve the zte_misc node to exercise zlog_test registration failure. */
#include <linux/module.h>
#include "../../../variants/protected/zte_misc/zte_misc_owned.h"

static int collision_set(const char *value, const void *arg)
{
	return 0;
}

static const struct zte_misc_ops collision_node = {
	.node_name = "zlog_enable_test",
	.set = collision_set,
};

static int __init collision_init(void)
{
	return zte_misc_register_owned(&collision_node, NULL, THIS_MODULE);
}

static void __exit collision_exit(void)
{
	WARN_ON(zte_misc_unregister_owned(&collision_node, NULL, THIS_MODULE));
}
module_init(collision_init);
module_exit(collision_exit);
MODULE_LICENSE("GPL");
