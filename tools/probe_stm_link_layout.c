// SPDX-License-Identifier: GPL-2.0
/* Build as an object only. Never load this probe. */
#include <linux/module.h>
#include <linux/stm.h>
#include "stm.h"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(stm_source_device, data);
OFF(stm_source_device, link_lock);
OFF(stm_source_device, link);
OFF(stm_source_device, link_entry);
OFF(stm_source_device, output);
OFF(stm_device, owner);
OFF(stm_device, data);
OFF(stm_device, link_lock);
OFF(stm_output, master);
OFF(stm_output, channel);
OFF(stm_source_data, unlink);
OFF(stm_data, unlink);
OFF(device, init_name);
const unsigned long off_device_kobj_name = offsetof(struct device, kobj.name);
MODULE_LICENSE("GPL");
