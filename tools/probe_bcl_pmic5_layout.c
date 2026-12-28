// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe for the ARM64 BCL test harness. */
#include "bcl_pmic5.c"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(thermal_zone_device, devdata);
OFF(thermal_zone_device, trips);
OFF(thermal_trip_desc, trip);
const unsigned long size_thermal_trip_desc = sizeof(struct thermal_trip_desc);
OFF(bcl_peripheral_data, irq_num);
OFF(bcl_peripheral_data, status_bit_idx);
OFF(bcl_peripheral_data, last_val);
OFF(bcl_peripheral_data, def_vbat_min_thresh);
OFF(bcl_peripheral_data, state_trans_lock);
OFF(bcl_peripheral_data, irq_enabled);
OFF(bcl_peripheral_data, type);
OFF(bcl_peripheral_data, tz_dev);
OFF(bcl_peripheral_data, dev);
OFF(bcl_device, regmap);
OFF(bcl_device, fg_bcl_addr);
OFF(bcl_device, dig_major);
OFF(bcl_device, no_bit_shift);
OFF(bcl_device, ipc_log);
OFF(bcl_device, param);
OFF(bcl_device, desc);
OFF(bcl_desc, vadc_type);
OFF(bcl_desc, vbat_regs);
OFF(bcl_desc, vbat_zone_enabled);
OFF(bcl_desc, vcmp_thresh_base);
OFF(bcl_desc, vcmp_thresh_max);
OFF(task_struct, comm);
const unsigned long size_bcl_peripheral_data = sizeof(struct bcl_peripheral_data);
MODULE_LICENSE("GPL");
