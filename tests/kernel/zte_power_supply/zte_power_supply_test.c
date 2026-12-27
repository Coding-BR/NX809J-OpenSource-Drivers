// SPDX-License-Identifier: GPL-2.0-only
/* ARM64 guest only. Both supplies and all values live in RAM. */
#define pr_fmt(fmt) "zte-psy-test: " fmt
#include <linux/device.h>
#include <linux/module.h>
#include <linux/workqueue.h>
#include "../../../variants/u30-reference/zte_power_supply/zte_power_supply_types.h"

#ifndef ZTE_POWER_SUPPLY_QEMU_TEST
#error "Only build this fixture for the virtual kernel"
#endif

static_assert(POWER_SUPPLY_PROP_CHARGING_ENABLED == 3);
static_assert(POWER_SUPPLY_PROP_BATTERY_CHARGING_ENABLED == 4);
static_assert(POWER_SUPPLY_PROP_USB_SUSPEND == 17);
static_assert(POWER_SUPPLY_PROP_USB_PRESENT == 18);

struct fixture {
	unsigned long probe_mask;
	int values[2];
	atomic_t changes;
};

static struct fixture batt = { .values = { 1, 0 } };
static struct fixture usb = { .values = { 0, 1 } };
static struct device *parent;
static void *group;
static struct zte_power_supply *battery, *port;
static enum zte_power_supply_property batt_props[] = {
	POWER_SUPPLY_PROP_CHARGING_ENABLED,
	POWER_SUPPLY_PROP_BATTERY_CHARGING_ENABLED,
};
static enum zte_power_supply_property usb_props[] = {
	POWER_SUPPLY_PROP_USB_SUSPEND,
	POWER_SUPPLY_PROP_USB_PRESENT,
};

static int test_get(struct zte_power_supply *psy, enum zte_power_supply_property prop,
		    union power_supply_propval *val)
{
	struct fixture *data = zte_power_supply_get_drvdata(psy);
	int i;

	for (i = 0; i < psy->desc->num_properties; i++) {
		if (psy->desc->properties[i] == prop) {
			val->intval = READ_ONCE(data->values[i]);
			return 0;
		}
	}
	return -EINVAL;
}

static int test_set(struct zte_power_supply *psy, enum zte_power_supply_property prop,
		    const union power_supply_propval *val)
{
	struct fixture *data = zte_power_supply_get_drvdata(psy);

	/* USB exposes a writable suspend file but rejects the actual write. */
	if (data != &batt || (prop != batt_props[0] && prop != batt_props[1]) ||
	    (val->intval != 0 && val->intval != 1))
		return -EINVAL;
	WRITE_ONCE(data->values[prop == batt_props[1]], val->intval);
	return 0;
}

static int test_writeable(struct zte_power_supply *psy,
			  enum zte_power_supply_property prop)
{
	struct fixture *data = zte_power_supply_get_drvdata(psy);

	/* The class must consult the descriptor while device_add() creates files. */
	if (!psy->initialized && !atomic_read(&psy->use_cnt))
		data->probe_mask |= BIT(prop);
	return prop == batt_props[0] || prop == batt_props[1] || prop == usb_props[0];
}

static void battery_changed(struct zte_power_supply *psy)
{
	struct fixture *data = zte_power_supply_get_drvdata(psy);

	atomic_inc(&data->changes);
}

static const struct zte_power_supply_desc batt_desc = {
	.name = "zte_battery",
	.type = POWER_SUPPLY_TYPE_UNKNOWN,
	.properties = batt_props,
	.num_properties = ARRAY_SIZE(batt_props),
	.get_property = test_get,
	.set_property = test_set,
	.property_is_writeable = test_writeable,
	.external_power_changed = battery_changed,
};

static const struct zte_power_supply_desc usb_desc = {
	.name = "zte_usb",
	.type = POWER_SUPPLY_TYPE_USB,
	.properties = usb_props,
	.num_properties = ARRAY_SIZE(usb_props),
	.get_property = test_get,
	.set_property = test_set,
	.property_is_writeable = test_writeable,
};

static bool lookup_matches(const char *name, struct zte_power_supply *expected)
{
	struct zte_power_supply *found = zte_power_supply_get_by_name(name);
	bool ok = found == expected;

	if (IS_ERR_OR_NULL(found))
		return ok;
	ok = ok && atomic_read(&found->use_cnt) == 2;
	zte_power_supply_put(found);
	return ok && expected && atomic_read(&expected->use_cnt) == 1;
}

static void cleanup(void)
{
	if (!IS_ERR_OR_NULL(port)) {
		/* Exercise unregister with a pending notification. */
		zte_power_supply_changed(port);
		zte_power_supply_unregister(port);
	}
	if (group)
		devres_release_group(parent, group);
	if (!lookup_matches(usb_desc.name, NULL) || !lookup_matches(batt_desc.name, NULL))
		pr_err("FAIL stale lookup after removal\n");
	root_device_unregister(parent);
}

#define CHECK(cond) do {						\
	if (!(cond)) {							\
		pr_err("FAIL line %d: %s\n", __LINE__, #cond);		\
		goto fail;						\
	}								\
} while (0)

static int __init test_init(void)
{
	static struct zte_power_supply inactive;
	static char *targets[] = { "zte_battery" };
	struct power_supply_config battery_cfg = { .drv_data = &batt };
	struct power_supply_config usb_cfg = {
		.drv_data = &usb,
		.supplied_to = targets,
		.num_supplicants = ARRAY_SIZE(targets),
	};
	union power_supply_propval val = { .intval = 0 };
	int changes;

	parent = root_device_register("zte_psy_fixture");
	if (IS_ERR(parent))
		return PTR_ERR(parent);

	CHECK(lookup_matches("zte_absent", NULL));
	CHECK(PTR_ERR_OR_ZERO(zte_power_supply_register(parent, NULL, NULL)) == -EINVAL);
	CHECK(zte_power_supply_get_property(&inactive, batt_props[0], &val) == -EAGAIN);
	CHECK(zte_power_supply_set_property(&inactive, batt_props[0], &val) == -ENODEV);
	inactive.initialized = true;
	CHECK(zte_power_supply_get_property(&inactive, batt_props[0], &val) == -ENODEV);
	CHECK(zte_power_supply_get_by_phandle_array(NULL, "power-supplies", NULL, 0) == -EINVAL);

	/* Unregister immediately, without first draining deferred registration. */
	port = zte_power_supply_register(parent, &usb_desc, &usb_cfg);
	CHECK(!IS_ERR_OR_NULL(port));
	zte_power_supply_unregister(port);
	port = NULL;
	CHECK(lookup_matches(usb_desc.name, NULL));
	usb.probe_mask = 0;

	group = devres_open_group(parent, NULL, GFP_KERNEL);
	CHECK(group);
	battery = zte_devm_power_supply_register(parent, &batt_desc, &battery_cfg);
	devres_close_group(parent, group);
	CHECK(!IS_ERR_OR_NULL(battery));
	port = zte_power_supply_register(parent, &usb_desc, &usb_cfg);
	CHECK(!IS_ERR_OR_NULL(port));
	CHECK(batt.probe_mask == (BIT(3) | BIT(4)));
	CHECK(usb.probe_mask == (BIT(17) | BIT(18)));
	CHECK(lookup_matches(batt_desc.name, battery));
	CHECK(lookup_matches(usb_desc.name, port));
	CHECK(zte_power_supply_get_drvdata(battery) == &batt);
	CHECK(zte_power_supply_get_drvdata(port) == &usb);

	flush_delayed_work(&battery->deferred_register_work);
	flush_delayed_work(&port->deferred_register_work);
	flush_work(&battery->changed_work);
	flush_work(&port->changed_work);
	changes = atomic_read(&batt.changes);
	CHECK(changes == 1);
	zte_power_supply_changed(port);
	flush_work(&port->changed_work);
	CHECK(atomic_read(&batt.changes) == changes + 1);

	CHECK(!zte_power_supply_get_property(port, usb_props[1], &val) && val.intval == 1);
	CHECK(zte_power_supply_set_property(port, usb_props[0], &val) == -EINVAL);
	CHECK(zte_power_supply_get_property(port, batt_props[0], &val) == -EINVAL);
	CHECK(zte_power_supply_set_property(battery, usb_props[1], &val) == -EINVAL);
	val.intval = 0;
	CHECK(!zte_power_supply_set_property(battery, batt_props[0], &val));
	val.intval = 1;
	CHECK(!zte_power_supply_get_property(battery, batt_props[0], &val) && val.intval == 0);
	val.intval = 1;
	CHECK(!zte_power_supply_set_property(battery, batt_props[0], &val));
	pr_info("PASS properties 3/4, 17/18, probe, lookup, errors, notifications, early removal\n");
	return 0;
fail:
	cleanup();
	return -EINVAL;
}

module_init(test_init);
module_exit(cleanup);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("NX809J zte_power_supply synthetic ARM64 guest test");
