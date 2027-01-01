// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kobject.h>
#include "defs.h"

int syna_sysfs_create_dir(struct syna_tcm *tcm, struct platform_device *parent)
{
	int ret;

	tcm->sysfs_dir = kobject_create_and_add("sysfs", &parent->dev.kobj);
	if (!tcm->sysfs_dir) {
		pr_err("%s: Fail to create sysfs directory\n", __func__);
		return -ENOTDIR;
	}
	ret = sysfs_create_group(tcm->sysfs_dir, &attr_group);
	if (ret < 0) {
		pr_err("%s: Fail to create sysfs group\n", __func__);
		goto put_dir;
	}
	ret = syna_testing_create_dir(tcm);
	if (ret < 0) {
		pr_err("%s: Fail to create testing sysfs\n", __func__);
		sysfs_remove_group(tcm->sysfs_dir, &attr_group);
		goto put_dir;
	}
	return 0;

put_dir:
	kobject_put(tcm->sysfs_dir);
	return ret;
}
