// SPDX-License-Identifier: GPL-2.0-only
#include <linux/device.h>
#include <linux/kobject.h>
#include "defs.h"

ssize_t syna_sysfs_fw_update_store(struct kobject *kobj,
				   struct kobj_attribute *attr,
				   const char *buf, size_t count)
{
	struct syna_tcm *tcm = dev_get_drvdata(kobj_to_dev(kobj->parent->parent));
	unsigned int value;
	int ret;

	if (!(tcm->connected & 1)) {
		pr_warn("%s: Device is NOT connected\n", __func__);
		return count;
	}
	if (kstrtouint(buf, 10, &value))
		return -EINVAL;

	ret = syna_dev_do_reflash(tcm, true);
	if (ret < 0) {
		pr_err("%s: Fail to do reflash\n", __func__);
		return ret;
	}
	if (tcm->tcm_dev->firmware_mode == 1)
		tcm->set_up_app_fw(tcm);
	return (s32)count;
}
