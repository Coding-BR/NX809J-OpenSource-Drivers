// SPDX-License-Identifier: GPL-2.0-only
#include <linux/kobject.h>
#include "defs.h"

int syna_testing_create_dir(struct syna_tcm *tcm)
{
	int ret;

	tcm->testing_dir = kobject_create_and_add("testing", tcm->sysfs_dir);
	if (!tcm->testing_dir) {
		pr_err("%s: Fail to create testing directory\n", __func__);
		return -EINVAL;
	}
	ret = sysfs_create_group(tcm->testing_dir, &attr_testing_group);
	if (ret < 0) {
		pr_err("%s: Fail to create sysfs group\n", __func__);
		kobject_put(tcm->testing_dir);
		return ret;
	}
	return 0;
}
