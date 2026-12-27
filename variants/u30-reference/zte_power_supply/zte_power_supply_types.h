/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * Adapted from ZTE U30 Air kernel, include/linux/zte_power_supply.h.
 * Commit b50db5b6224c11db42a246e8fcdaad1e1d59f478.
 * Copyright (c) 2007 Anton Vorontsov, 2004 Szabolcs Gyurko,
 * 2003 Ian Molton. See the unmodified reference under references/zte-u30-air/.
 */
#ifndef NX809J_ZTE_POWER_SUPPLY_TYPES_H
#define NX809J_ZTE_POWER_SUPPLY_TYPES_H

#ifndef ZTE_POWER_SUPPLY_HOST_TEST
#include <linux/power_supply.h>
#endif

/*
 * For systems where the charger determines the maximum battery capacity
 * the min and max fields should be used to present these values to user
 * space. Unused/unknown fields will not appear in sysfs.
 */
enum zte_power_supply_property {
	/* Local extensions */
	POWER_SUPPLY_PROP_USB_HC = 0,
	POWER_SUPPLY_PROP_USB_OTG,
	POWER_SUPPLY_PROP_CHARGE_ENABLED,
	POWER_SUPPLY_PROP_CHARGING_ENABLED,
	POWER_SUPPLY_PROP_BATTERY_CHARGING_ENABLED,
	POWER_SUPPLY_PROP_SET_SHIP_MODE,
	POWER_SUPPLY_PROP_RESISTANCE_ID,
	POWER_SUPPLY_PROP_INPUT_SUSPEND,
	POWER_SUPPLY_PROP_RECHARGE_SOC,
	POWER_SUPPLY_PROP_CAPACITY_RAW,
	POWER_SUPPLY_PROP_CURRENT_COUNTER_ZTE,
	POWER_SUPPLY_PROP_BATTERY_ID,
	POWER_SUPPLY_PROP_TUNING_VINDPM,
	POWER_SUPPLY_PROP_FEED_WATCHDOG,
	POWER_SUPPLY_PROP_SET_WATCHDOG_TIMER,
	POWER_SUPPLY_PROP_CHARGE_DONE,
	POWER_SUPPLY_PROP_LPM_USB_DISCON,
	POWER_SUPPLY_PROP_USB_SUSPEND,
	POWER_SUPPLY_PROP_USB_PRESENT,
};

struct zte_power_supply {
	const struct zte_power_supply_desc *desc;

	char **supplied_to;
	size_t num_supplicants;

	char **supplied_from;
	size_t num_supplies;
	struct device_node *of_node;

	/* Driver private data */
	void *drv_data;

	/* private */
	struct device dev;
	struct work_struct changed_work;
	struct delayed_work deferred_register_work;
	spinlock_t changed_lock;
	bool changed;
	bool initialized;
	bool removing;
	atomic_t use_cnt;
#ifdef CONFIG_THERMAL
	struct thermal_zone_device *tzd;
	struct thermal_cooling_device *tcd;
#endif

#ifdef CONFIG_LEDS_TRIGGERS
	struct led_trigger *charging_full_trig;
	char *charging_full_trig_name;
	struct led_trigger *charging_trig;
	char *charging_trig_name;
	struct led_trigger *full_trig;
	char *full_trig_name;
	struct led_trigger *online_trig;
	char *online_trig_name;
	struct led_trigger *charging_blink_full_solid_trig;
	char *charging_blink_full_solid_trig_name;
#endif
};


/* Description of power supply */
struct zte_power_supply_desc {
	const char *name;
	enum power_supply_type type;
	enum power_supply_usb_type *usb_types;
	size_t num_usb_types;
	enum zte_power_supply_property *properties;
	size_t num_properties;

	/*
	 * Functions for drivers implementing power supply class.
	 * These shouldn't be called directly by other drivers for accessing
	 * this power supply. Instead use power_supply_*() functions (for
	 * example power_supply_get_property()).
	 */
	int (*get_property)(struct zte_power_supply *psy,
			    enum zte_power_supply_property psp,
			    union power_supply_propval *val);
	int (*set_property)(struct zte_power_supply *psy,
			    enum zte_power_supply_property psp,
			    const union power_supply_propval *val);
	/*
	 * property_is_writeable() will be called during registration
	 * of power supply. If this happens during device probe then it must
	 * not access internal data of device (because probe did not end).
	 */
	int (*property_is_writeable)(struct zte_power_supply *psy,
				     enum zte_power_supply_property psp);
	void (*external_power_changed)(struct zte_power_supply *psy);
	void (*set_charged)(struct zte_power_supply *psy);

	/*
	 * Set if thermal zone should not be created for this power supply.
	 * For example for virtual supplies forwarding calls to actual
	 * sensors or other supplies.
	 */
	bool no_thermal;
	/* For APM emulation, think legacy userspace. */
	int use_for_apm;
};


/* Public API used by the NX809J charging consumers and the ARM64 tests. */
struct zte_power_supply *zte_power_supply_get_by_name(const char *name);
void zte_power_supply_put(struct zte_power_supply *psy);
void *zte_power_supply_get_drvdata(struct zte_power_supply *psy);
void zte_power_supply_changed(struct zte_power_supply *psy);
int zte_power_supply_get_property(struct zte_power_supply *psy,
				  enum zte_power_supply_property psp,
				  union power_supply_propval *val);
int zte_power_supply_set_property(struct zte_power_supply *psy,
				  enum zte_power_supply_property psp,
				  const union power_supply_propval *val);
int zte_power_supply_get_by_phandle_array(struct device_node *np, const char *property,
					  struct zte_power_supply **psy, ssize_t size);
struct zte_power_supply *
zte_power_supply_register(struct device *parent, const struct zte_power_supply_desc *desc,
			  const struct power_supply_config *cfg);
struct zte_power_supply *
zte_devm_power_supply_register(struct device *parent,
			       const struct zte_power_supply_desc *desc,
			       const struct power_supply_config *cfg);
void zte_power_supply_unregister(struct zte_power_supply *psy);

#endif /* NX809J_ZTE_POWER_SUPPLY_TYPES_H */
