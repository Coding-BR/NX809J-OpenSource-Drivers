// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t syna_sysfs_reset_store(struct kobject *kobj, struct kobj_attribute *attr,
			       const char *buf, size_t count)
{
	struct syna_tcm *tcm = dev_get_drvdata(kobj_to_dev(kobj->parent->parent));
	struct syna_hw_interface *hw = tcm->hw_if;
	unsigned int option = 0;
	u8 code = 0;
	int ret;

	if (kstrtouint(buf, 10, &option))
		return -EINVAL;
	if (!(tcm->connected & 1))
		return count;
	if (tcm->power_state == 3 || option == 2) {
		if (!hw->hw_reset)
			return 0;
		hw->hw_reset(hw);
		if (!(hw->irq_enabled & 1))
			syna_tcm_get_event_data(tcm->tcm_dev, &code, NULL);
	} else {
		if (option != 1)
			return -EINVAL;
		ret = syna_tcm_reset(tcm->tcm_dev, tcm->tcm_dev->command_delay_ms);
		if (ret < 0)
			return ret;
	}
	return (s32)count;
}
