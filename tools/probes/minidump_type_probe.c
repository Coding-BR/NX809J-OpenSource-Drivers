// SPDX-License-Identifier: GPL-2.0-only
// Compile-only type probe. The bodies are never linked or used as a provider.
#include <linux/export.h>
#include <soc/qcom/minidump.h>

int msm_minidump_add_region(const struct md_region *entry) { return 0; }
bool msm_minidump_enabled(void) { return false; }
EXPORT_SYMBOL_GPL(msm_minidump_add_region);
EXPORT_SYMBOL_GPL(msm_minidump_enabled);
