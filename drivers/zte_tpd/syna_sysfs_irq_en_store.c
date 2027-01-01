// SPDX-License-Identifier: GPL-2.0-only
#include <linux/device.h>
#include <linux/kobject.h>
#include "defs.h"

ssize_t syna_sysfs_irq_en_store(struct kobject *kobj,
			       struct kobj_attribute *attr,
			       const char *buf, size_t count)
{
	struct syna_tcm *tcm = dev_get_drvdata(kobj_to_dev(kobj->parent->parent));
	struct syna_hw_interface *hw = tcm->hw_if;
	unsigned int enable = 0;
	int ret;

	if (kstrtouint(buf, 10, &enable))
		return -EINVAL;
	if (!hw || !hw->tcm_platform.enable_irq)
		return 0;
	if (!(tcm->connected & 1)) {
		pr_warn("%s: Device is NOT connected\n", __func__);
		return count;
	}
	if (tcm->power_state == 3) {
		pr_warn("%s: Device in BARE connection\n", __func__);
		return (s32)count;
	}
	if (enable > 1)
		return -EINVAL;

	ret = hw->tcm_platform.enable_irq(&hw->tcm_platform, enable);
	if (ret < 0)
		return ret;
	return (s32)count;
}
