// Run the existing host suite against the isolated ABI draft, then check USB validation.
#define main baseline_main
#include "host_test.c"
#undef main

enum power_supply_usb_type { TEST_USB_TYPE = 0 };

#ifdef ZTE_POWER_SUPPLY_U30_TEST
static int get_with_errors(struct zte_power_supply *psy,
			   enum zte_power_supply_property prop,
			   union power_supply_propval *val)
{
	if (prop == POWER_SUPPLY_PROP_USB_HC)
		return -ENODATA;
	if (prop == POWER_SUPPLY_PROP_USB_OTG)
		return -ENODEV;
	return test_get_property(psy, prop, val);
}

static void test_nx809j_attributes(void)
{
	static const char *const names[] = {
		"USB_HC", "USB_OTG", "CHARGE_ENABLED", "CHARGING_ENABLED",
		"BATTERY_CHARGING_ENABLED", "SET_SHIP_MODE", "RESISTANCE_ID",
		"INPUT_SUSPEND", "RECHARGE_SOC", "CAPACITY_RAW",
		"CURRENT_COUNTER_ZTE", "BATTERY_ID", "TUNING_VINDPM",
		"FEED_WATCHDOG", "SET_WATCHDOG_TIMER", "CHARGE_DONE",
		"LPM_USB_DISCON", "USB_SUSPEND", "USB_PRESENT"
	};
	enum zte_power_supply_property props[ARRAY_SIZE(names)];
	struct supply_values values = { 0 };
	struct zte_power_supply_desc desc = battery_desc;
	struct zte_power_supply psy = { .desc = &desc, .drv_data = &values };
	struct kobj_uevent_env env = { 0 };
	struct device_attribute *first = &zte_power_supply_attrs[0].dev_attr;
	char expected[128], buf[128];
	int i, j;

	static_assert(ARRAY_SIZE(names) == MAX_PSY_ATTRS);
	psy.dev.driver_data = &psy;
	psy.dev.kobj.dev = &psy.dev;
	desc.properties = props;
	desc.num_properties = ARRAY_SIZE(props);
	zte_power_supply_init_attrs(&zte_power_supply_dev_type);
	for (i = 0; i < MAX_PSY_ATTRS; i++) {
		props[i] = i;
		values.values[i] = i - 9;
	}
	/* Simulate device_add before the first reference becomes available. */
	CHECK(power_supply_attr_is_visible(&psy.dev.kobj, &first->attr, 0) == 0644);
	CHECK(zte_power_supply_property_is_writeable(&psy, props[0]) == -ENODEV);
	desc.property_is_writeable = NULL;
	CHECK(power_supply_attr_is_visible(&psy.dev.kobj, &first->attr, 0) == 0444);
	CHECK(power_supply_attr_is_visible(&psy.dev.kobj, &first->attr, -1) == 0);
	CHECK(zte_power_supply_uevent(&psy.dev, &env) == -EAGAIN);
	atomic_set(&psy.use_cnt, 1);
	psy.initialized = true;
	env.count = 0;
	CHECK(zte_power_supply_uevent(&psy.dev, &env) == 0);
	CHECK(env.count == MAX_PSY_ATTRS + 1);
	for (i = 0; i < MAX_PSY_ATTRS; i++) {
		struct device_attribute *attr = &zte_power_supply_attrs[i].dev_attr;

		for (j = 0; names[i][j]; j++)
			expected[j] = tolower(names[i][j]);
		expected[j] = '\0';
		CHECK(!strcmp(attr->attr.name, expected));
		snprintf(expected, sizeof(expected), "%d\n", i - 9);
		CHECK(attr->show(&psy.dev, attr, buf) == (ssize_t)strlen(expected));
		CHECK(!strcmp(buf, expected));
		snprintf(expected, sizeof(expected), "POWER_SUPPLY_%s=%d", names[i], i - 9);
		CHECK(!strcmp(env.vars[i + 1], expected));
	}
	CHECK(first->store(&psy.dev, first, "Charging\n", 9) == -EINVAL);
	CHECK(values.values[0] == -9);
	desc.get_property = get_with_errors;
	env.count = 0;
	CHECK(zte_power_supply_uevent(&psy.dev, &env) == 0);
	CHECK(env.count == MAX_PSY_ATTRS - 1);
	CHECK(!strcmp(env.vars[1], "POWER_SUPPLY_CHARGE_ENABLED=-7"));
	props[0] = (enum zte_power_supply_property)POWER_SUPPLY_PROP_USB_TYPE;
	env.count = 0;
	CHECK(zte_power_supply_uevent(&psy.dev, &env) == -EINVAL);
	CHECK(host.bugs == 0);
}

static void test_wakeup_failure(void)
{
	struct device parent = { 0 };
	struct zte_power_supply *supply;
	int released = host.device_releases;

	CHECK(zte_power_supply_init() == 0);
	host.fail_wakeup = 1;
	supply = zte_power_supply_register(&parent, &battery_desc, NULL);
	host.fail_wakeup = 0;
	CHECK(IS_ERR(supply) && PTR_ERR(supply) == -EIO);
	CHECK(zte_power_supply_class->device_count == 0);
	CHECK(host.device_releases == released + 1);
	zte_power_supply_exit();
}
#endif

static void test_multiple_supplies(void)
{
	static const struct zte_power_supply_desc second_desc = {
		.name = "usb2", .type = POWER_SUPPLY_TYPE_USB,
		.properties = test_properties, .num_properties = ARRAY_SIZE(test_properties),
		.get_property = test_get_property,
	};
	struct device_node first = { .id = 31 }, second = { .id = 32 };
	struct device_node target = { .id = 33, .power_supplies = { &first, &second },
				      .power_supply_count = 2 };
	struct device parent = { 0 };
	struct power_supply_config a = { .of_node = &first };
	struct power_supply_config b = { .of_node = &second };
	struct power_supply_config c = { .of_node = &target };
	struct zte_power_supply *one, *two, *consumer;

	CHECK(zte_power_supply_init() == 0);
	one = zte_power_supply_register(&parent, &usb_desc, &a);
	two = zte_power_supply_register(&parent, &second_desc, &b);
	CHECK(!IS_ERR(one) && !IS_ERR(two));
	if (!IS_ERR(one) && !IS_ERR(two)) {
#ifdef ZTE_POWER_SUPPLY_U30_TEST
		struct device_node parent_node = { .id = 34 };
		struct device_node lookup = { .power_supplies = { &parent_node },
					      .power_supply_count = 1 };
		struct zte_power_supply *found[2] = { 0 };
		int gets = host.device_gets, puts = host.borrowed_puts;

		parent.of_node = &parent_node;
		CHECK(zte_power_supply_get_by_phandle_array(&lookup, "power-supplies", found, -1) == -EINVAL);
		CHECK(zte_power_supply_get_by_phandle_array(&lookup, "power-supplies", found, 1) == -EOVERFLOW);
		CHECK(host.device_gets == gets + 1 && host.borrowed_puts == puts + 1);
		CHECK(atomic_read(&one->use_cnt) == 1 && atomic_read(&two->use_cnt) == 1);
		CHECK(zte_power_supply_get_by_phandle_array(&lookup, "power-supplies", found, 2) == 2);
		CHECK(found[0] == one && found[1] == two);
		if (found[0])
			zte_power_supply_put(found[0]);
		if (found[1])
			zte_power_supply_put(found[1]);
		CHECK(host.device_gets == gets + 3 && host.borrowed_puts == puts + 3);
		CHECK(atomic_read(&one->use_cnt) == 1 && atomic_read(&two->use_cnt) == 1);
#endif
		consumer = zte_power_supply_register(&parent, &battery_desc, &c);
		CHECK(!IS_ERR(consumer));
		if (!IS_ERR(consumer)) {
			CHECK(consumer->num_supplies == 2);
			CHECK(!strcmp(consumer->supplied_from[0], "usb"));
			CHECK(!strcmp(consumer->supplied_from[1], "usb2"));
			zte_power_supply_unregister(consumer);
		}
	}
	if (!IS_ERR(two))
		zte_power_supply_unregister(two);
	if (!IS_ERR(one))
		zte_power_supply_unregister(one);
	zte_power_supply_exit();
}

int main(void)
{
	static enum zte_power_supply_property properties[] = {
		ZTE_POWER_SUPPLY_PROP_USB_TYPE
	};
	static enum power_supply_usb_type usb_types[] = { TEST_USB_TYPE };
	struct zte_power_supply_desc desc = battery_desc;
	struct device parent = { 0 };
	struct zte_power_supply *result;

	if (baseline_main())
		return 1;
	reset_host();
#ifdef ZTE_POWER_SUPPLY_U30_TEST
	test_nx809j_attributes();
	test_wakeup_failure();
	{
		struct zte_power_supply psy = { .desc = &battery_desc };
		struct device dev = { .driver_data = &psy };

		dev_set_name(&dev, "%s", "renamed");
		CHECK(zte_power_supply_match_device_by_name(&dev, "battery") == 1);
		CHECK(zte_power_supply_match_device_by_name(&dev, "renamed") == 0);
	}
#endif
	test_multiple_supplies();
	CHECK(zte_power_supply_init() == 0);
	desc.properties = properties;
	desc.num_properties = ARRAY_SIZE(properties);
	result = zte_power_supply_register(&parent, &desc, NULL);
	CHECK(IS_ERR(result) && PTR_ERR(result) == -EINVAL);
	desc.usb_types = usb_types;
	result = zte_power_supply_register(&parent, &desc, NULL);
	CHECK(IS_ERR(result) && PTR_ERR(result) == -EINVAL);
	desc.num_usb_types = ARRAY_SIZE(usb_types);
	result = zte_power_supply_register(&parent, &desc, NULL);
	CHECK(!IS_ERR(result));
	if (!IS_ERR(result))
		zte_power_supply_unregister(result);
	zte_power_supply_exit();
	if (host.failures)
		return 1;
	puts("zte_power_supply USB descriptor tests: PASS");
	return 0;
}
