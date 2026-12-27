/* SPDX-License-Identifier: GPL-2.0-only */
/* Copyright (c) 2022-2024, Qualcomm Innovation Center, Inc. All rights reserved. */
#ifndef NX809J_THERMAL_ZONE_INTERNAL_H
#define NX809J_THERMAL_ZONE_INTERNAL_H
#include "thermal_core.h"

static inline int qti_tz_change_mode(struct thermal_zone_device *tz,
				    enum thermal_device_mode mode)
{
	struct thermal_trip_desc *td;
	struct thermal_instance *instance;

	if (!tz)
		return 0;
	tz->passive = 0;
	tz->temperature = THERMAL_TEMP_INVALID;
	tz->prev_low_trip = -INT_MAX;
	tz->prev_high_trip = INT_MAX;
	for_each_trip_desc(tz, td) {
		list_for_each_entry(instance, &td->thermal_instances, trip_node) {
			instance->initialized = false;
			if (mode == THERMAL_DEVICE_DISABLED) {
				instance->target = THERMAL_NO_TARGET;
				instance->cdev->updated = false;
				thermal_cdev_update(instance->cdev);
			}
		}
	}
	return 0;
}

static inline int qti_tz_get_trend(struct thermal_zone_device *tz,
		const struct thermal_trip *trip, enum thermal_trend *trend)
{
	struct thermal_trip_desc *td;
	struct thermal_instance *instance;
	int temp, trip_temp, trip_hyst;
	bool monitor = false;

	if (!tz || !trip)
		return -EINVAL;
	trip_temp = READ_ONCE(trip->temperature);
	trip_hyst = READ_ONCE(trip->hysteresis);
	temp = READ_ONCE(tz->temperature);
	td = trip_to_trip_desc(trip);
	list_for_each_entry(instance, &td->thermal_instances, trip_node) {
		if (instance->trip != trip)
			continue;
		if (instance->lower != instance->upper)
			return -EINVAL;
		monitor = true;
	}
	if (monitor && temp < trip_temp && temp > trip_temp - trip_hyst) {
		*trend = THERMAL_TREND_STABLE;
		return 0;
	}
	return -EINVAL;
}
#endif
