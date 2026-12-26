/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * Included by zte_misc.c after node_ops_list. Names in that table are
 * immutable. Bindings are published as a unit and live through an SRCU grace
 * period after removal. All registration and removal calls may sleep.
 */
struct zte_misc_binding {
	struct zte_misc_ops ops;
	const struct zte_misc_ops *identity;
	struct module *owner;
	bool owned;
};

static DEFINE_MUTEX(zte_misc_registry_lock);
DEFINE_STATIC_SRCU(zte_misc_registry_srcu);
static struct zte_misc_binding __rcu *zte_misc_bindings[NODE_OPS_COUNT];
static bool zte_misc_retiring[NODE_OPS_COUNT];

static int zte_misc_find_node(const char *name)
{
	size_t i;

	if (!name || !*name)
		return -EINVAL;
	for (i = 0; i < NODE_OPS_COUNT; i++)
		if (!strcmp(node_ops_list[i].node_name, name))
			return i;
	return -EINVAL;
}

static int zte_misc_bind(const struct zte_misc_ops *ops, void *arg,
			 struct module *owner, bool owned)
{
	struct zte_misc_binding *binding;
	int index, ret = 0;

	if (!ops)
		return -EINVAL;
	index = zte_misc_find_node(ops->node_name);
	if (index < 0)
		return index;
	if (owned && !ops->get && !ops->set)
		return -EINVAL;

	binding = kzalloc(sizeof(*binding), GFP_KERNEL);
	if (!binding)
		return -ENOMEM;
	binding->ops = *ops;
	binding->ops.node_name = node_ops_list[index].node_name;
	binding->ops.arg = arg ? arg : ops->arg;
	binding->identity = ops;
	binding->owner = owner;
	binding->owned = owned;

	mutex_lock(&zte_misc_registry_lock);
	if (zte_misc_retiring[index])
		ret = -EBUSY;
	else if (rcu_access_pointer(zte_misc_bindings[index]))
		ret = -EFAULT;
	else if (!owned && !binding->ops.get && !binding->ops.set &&
		 !binding->ops.free && !binding->ops.arg)
		ret = 1; /* Legacy empty registration has no effect. */
	else
		rcu_assign_pointer(zte_misc_bindings[index], binding);
	mutex_unlock(&zte_misc_registry_lock);

	if (ret)
		kfree(binding);
	return ret == 1 ? 0 : ret;
}

int zte_misc_register_callback(struct zte_misc_ops *node_ops, void *arg)
{
	return zte_misc_bind(node_ops, arg, NULL, false);
}
EXPORT_SYMBOL(zte_misc_register_callback);

int zte_misc_register_owned(const struct zte_misc_ops *ops, void *arg,
			    struct module *owner)
{
	return zte_misc_bind(ops, arg, owner, true);
}
EXPORT_SYMBOL_GPL(zte_misc_register_owned);

int zte_misc_unregister_owned(const struct zte_misc_ops *ops, void *arg,
			      struct module *owner)
{
	struct zte_misc_binding *binding;
	int index, ret = 0;

	if (!ops)
		return -EINVAL;
	index = zte_misc_find_node(ops->node_name);
	if (index < 0)
		return index;

	mutex_lock(&zte_misc_registry_lock);
	binding = rcu_dereference_protected(zte_misc_bindings[index],
					lockdep_is_held(&zte_misc_registry_lock));
	if (zte_misc_retiring[index])
		ret = -EBUSY;
	else if (!binding)
		ret = -ENOENT;
	else if (!binding->owned || binding->identity != ops ||
		 binding->ops.arg != (arg ? arg : ops->arg) ||
		 binding->owner != owner)
		ret = -EPERM;
	else {
		WRITE_ONCE(zte_misc_retiring[index], true);
		rcu_assign_pointer(zte_misc_bindings[index], NULL);
	}
	mutex_unlock(&zte_misc_registry_lock);
	if (ret)
		return ret;

	/* No registry mutex is held while callbacks finish. */
	synchronize_srcu(&zte_misc_registry_srcu);
	kfree(binding);
	mutex_lock(&zte_misc_registry_lock);
	WRITE_ONCE(zte_misc_retiring[index], false);
	mutex_unlock(&zte_misc_registry_lock);
	return 0;
}
EXPORT_SYMBOL_GPL(zte_misc_unregister_owned);

/* Keep the binding and owner alive throughout a possibly sleeping call. */
static int zte_misc_invoke(int index, char *buffer, const char *value,
			   int absent)
{
	struct zte_misc_binding *binding;
	int token, ret = absent;

	if (index < 0)
		return absent;
	token = srcu_read_lock(&zte_misc_registry_srcu);
	binding = srcu_dereference(zte_misc_bindings[index],
				   &zte_misc_registry_srcu);
	if (!binding)
		goto out;
	if (binding->owner && !try_module_get(binding->owner))
		goto out;
	if (buffer && binding->ops.get)
		ret = binding->ops.get(buffer, binding->ops.arg);
	else if (value && binding->ops.set)
		ret = binding->ops.set(value, binding->ops.arg);
	if (binding->owner)
		module_put(binding->owner);
out:
	srcu_read_unlock(&zte_misc_registry_srcu, token);
	return ret;
}

int zte_misc_get_node_val(const char *node_name)
{
	char buffer[64] = { 0 };
	int index = zte_misc_find_node(node_name);
	int value;

	if (index < 0)
		return -EINVAL;
	if (zte_misc_invoke(index, buffer, NULL, -EINVAL) < 0 ||
	    sscanf(buffer, "%d", &value) != 1)
		return -EINVAL;
	return value;
}
EXPORT_SYMBOL(zte_misc_get_node_val);

int zte_misc_common_callback_get(char *buffer, const struct kernel_param *kp)
{
	if (!buffer || !kp || !kp->name)
		return -EINVAL;
	return zte_misc_invoke(zte_misc_find_node(kp->name), buffer, NULL, 0);
}

int zte_misc_common_callback_set(const char *value, const struct kernel_param *kp)
{
	if (!value || !kp || !kp->name)
		return -EINVAL;
	return zte_misc_invoke(zte_misc_find_node(kp->name), NULL, value, 0);
}

/* Called after the platform driver is unregistered during module exit. */
static void zte_misc_registry_shutdown(void)
{
	struct zte_misc_binding *old[NODE_OPS_COUNT];
	size_t i;

	mutex_lock(&zte_misc_registry_lock);
	for (i = 0; i < NODE_OPS_COUNT; i++) {
		old[i] = rcu_dereference_protected(zte_misc_bindings[i],
					lockdep_is_held(&zte_misc_registry_lock));
		rcu_assign_pointer(zte_misc_bindings[i], NULL);
	}
	mutex_unlock(&zte_misc_registry_lock);
	synchronize_srcu(&zte_misc_registry_srcu);
	for (i = 0; i < NODE_OPS_COUNT; i++)
		kfree(old[i]);
}
