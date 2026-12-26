// Run the existing host suite against the isolated ABI draft, then check USB validation.
#define main baseline_main
#include "host_test.c"
#undef main

enum power_supply_usb_type { TEST_USB_TYPE = 0 };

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
