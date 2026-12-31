// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern struct attribute_group attr_debug_group;

ssize_t syna_sysfs_debug_store(struct kobject *kobj, struct kobj_attribute *attr,
			       const char *buf, size_t count)
{
	struct syna_tcm *tcm = dev_get_drvdata(kobj_to_dev(kobj->parent));
	unsigned int option = 0;
	int ret;

	if (kstrtouint(buf, 10, &option))
		return -EINVAL;

	if (!option) {
		if (tcm->utility_dir) {
			sysfs_remove_group(tcm->utility_dir, &attr_debug_group);
			kobject_put(tcm->utility_dir);
			tcm->utility_dir = NULL;
		}
		return count;
	}
	if (option != 1 || tcm->utility_dir)
		return -EINVAL;

	tcm->utility_dir = kobject_create_and_add("utility", tcm->sysfs_dir);
	if (!tcm->utility_dir)
		return -ENOTDIR;

	ret = sysfs_create_group(tcm->utility_dir, &attr_debug_group);
	if (ret < 0) {
		kobject_put(tcm->utility_dir);
		/* Avoid retaining a pointer to the released kobject on failure. */
		tcm->utility_dir = NULL;
		return -ENOTDIR;
	}
	return count;
}
