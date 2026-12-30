/* SPDX-License-Identifier: GPL-2.0-only */
/* Type-only probe. Never load. */
#include <linux/module.h>
#include <linux/smcinvoke_object.h>

int32_t get_client_env_object(struct Object *clientEnvObj)
{
	return -EOPNOTSUPP;
}
EXPORT_SYMBOL_GPL(get_client_env_object);
MODULE_LICENSE("GPL");
