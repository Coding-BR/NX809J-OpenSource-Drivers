// SPDX-License-Identifier: GPL-2.0-only
/*
 * Diagnostic reconstruction of one stock callback. The view describes only
 * offsets observed in the original binary. It is not a complete device type.
 * The helper declarations must be replaced by verified in-module definitions
 * before this code can be integrated into a driver.
 */
#include <linux/build_bug.h>
#include <linux/errno.h>
#include <linux/power_supply.h>
#include <linux/types.h>

struct zte_battery_probe_view {
	u8 prefix[0x188];
	u32 opcode;
	u8 reserved[0x416 - 0x18c];
	bool charging_enabled;
	bool charge_control_enabled;
};

static_assert(offsetof(struct zte_battery_probe_view, opcode) == 0x188);
static_assert(offsetof(struct zte_battery_probe_view, charging_enabled) == 0x416);
static_assert(offsetof(struct zte_battery_probe_view, charge_control_enabled) == 0x417);

struct zte_battery_probe_request {
	u32 owner;
	u32 type;
	u32 opcode;
	u32 battery_id;
	u32 property;
	u32 value;
};

static_assert(sizeof(struct zte_battery_probe_request) == 24);
extern void *zte_power_supply_get_drvdata(struct power_supply *psy);
extern int battery_chg_write(struct zte_battery_probe_view *bcdev, void *data,
			     int len, u32 wait_time);
extern int usb_psy_set_icl(struct zte_battery_probe_view *bcdev, u32 prop_id,
			   int value);

int zte_battery_psy_set_prop(struct power_supply *psy,
			    enum power_supply_property prop,
			    const union power_supply_propval *val)
{
	struct zte_battery_probe_view *bcdev = zte_power_supply_get_drvdata(psy);
	struct zte_battery_probe_request req;

	if (prop == 4) {
		bcdev->charge_control_enabled = val->intval == 1;
		req.owner = 0x800a;
		req.type = 1;
		req.opcode = bcdev->opcode;
		req.battery_id = 0;
		req.property = 31;
		req.value = val->intval == 1 ? ~0U : 0;
		return battery_chg_write(bcdev, &req, sizeof(req), 1000);
	}
	if (prop == 3) {
		bcdev->charging_enabled = val->intval == 1;
		return usb_psy_set_icl(bcdev, 5, val->intval == 1 ? -1 : 49000);
	}
	return -EINVAL;
}
