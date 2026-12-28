// SPDX-License-Identifier: GPL-2.0-only
// Type comparison only. Never load this probe.
#include <linux/module.h>
#include <linux/scmi_protocol.h>
#include <linux/qcom_scmi_vendor.h>
struct scmi_device *get_qcom_scmi_device(void) { return NULL; }
EXPORT_SYMBOL_GPL(get_qcom_scmi_device);
MODULE_LICENSE("GPL");
