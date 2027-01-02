// SPDX-License-Identifier: GPL-2.0-only
#include <linux/power_supply.h>
#include <linux/types.h>

extern void *zte_power_supply_get_drvdata(struct power_supply *psy);

int zte_battery_psy_get_prop(struct power_supply *psy,
                            enum power_supply_property prop,
                            union power_supply_propval *val)
{
	u8 *data = zte_power_supply_get_drvdata(psy);

	if (prop == 3)
		val->intval = data[1046];
	else if (prop == 4)
		val->intval = data[1047];
	return 0;
}

int zte_battery_psy_prop_is_writeable(struct power_supply *psy,
                                     enum power_supply_property prop)
{
	return (unsigned int)(prop - 3) < 2;
}

int zte_usb_psy_prop_is_writeable(struct power_supply *psy,
                                 enum power_supply_property prop)
{
	return prop == 17;
}
