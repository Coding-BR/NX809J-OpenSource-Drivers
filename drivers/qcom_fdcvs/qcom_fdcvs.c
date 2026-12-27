// SPDX-License-Identifier: GPL-2.0-only
/*
 * Independent reconstruction of the NX809J FDCVS platform driver.
 * See references/nx809j-qcom-fdcvs/SOURCE.md for evidence and limitations.
 */
#ifndef FDCVS_HOST_TEST
#include <linux/device.h>
#include <linux/err.h>
#include <linux/ktime.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/platform_device.h>
#include <linux/slab.h>
#include <linux/soc/qcom/qcom_aoss.h>
#include <linux/sysfs.h>
#endif

#define FDCVS_MAX_PROFILE 10
#define FDCVS_COMMAND_SIZE 100

struct fdcvs_data {
	struct mutex lock;
	u8 reserved[0x30 - sizeof(struct mutex)];
	struct qmp *qmp;
	unsigned int requested;
	unsigned int active;
	unsigned int interval_ms;
	ktime_t last_active;
	ktime_t last_inactive;
};

static ssize_t profile_index_show(struct device *dev,
				  struct device_attribute *attr, char *buf)
{
	struct fdcvs_data *data = dev_get_drvdata(dev);

	return scnprintf(buf, PAGE_SIZE, "%d\n", data->requested);
}

static ssize_t profile_index_store(struct device *dev,
				   struct device_attribute *attr,
				   const char *buf, size_t count)
{
	struct fdcvs_data *data = dev_get_drvdata(dev);
	char command[FDCVS_COMMAND_SIZE] = { 0 };
	ktime_t now = ktime_get();
	ktime_t elapsed;
	unsigned int index;
	int ret;

	if (kstrtouint(buf, 0, &index))
		return -EINVAL;
	if (index > FDCVS_MAX_PROFILE) {
		pr_err("profile index out of range\n");
		return -EINVAL;
	}

	mutex_lock(&data->lock);
	if (data->active && index) {
		elapsed = now - data->last_active;
		if (elapsed / 1000 < (s64)data->interval_ms * 1000)
			goto interval_busy;
	} else if (!data->active && index) {
		elapsed = now - data->last_inactive;
		if (elapsed / 1000 < (s64)data->interval_ms * 1000)
			goto interval_busy;
	}

	if (index == data->active)
		goto same_profile;

	data->requested = index;
	scnprintf(command, sizeof(command),
		  "{class: fdcvs, profile_index: %d}", index);
	ret = qmp_send(data->qmp, command, sizeof(command));
	if (ret) {
		pr_err("Error sending qmp message: %d\n", ret);
	} else {
		unsigned int active = data->requested;

		data->active = active;
		now = ktime_get();
		if (active)
			data->last_active = now;
		else
			data->last_inactive = now;
	}
	mutex_unlock(&data->lock);
	return count;

same_profile:
	pr_err("Error the same profile with same config as last time\n");
	goto unlock_busy;
interval_busy:
	pr_err("Retry after profile interval passed\n");
unlock_busy:
	mutex_unlock(&data->lock);
	return -EBUSY;
}

static ssize_t profile_interval_show(struct device *dev,
				     struct device_attribute *attr, char *buf)
{
	struct fdcvs_data *data = dev_get_drvdata(dev);

	return scnprintf(buf, PAGE_SIZE, "%d\n", data->interval_ms);
}

static ssize_t profile_interval_store(struct device *dev,
				      struct device_attribute *attr,
				      const char *buf, size_t count)
{
	struct fdcvs_data *data = dev_get_drvdata(dev);
	unsigned int interval;

	if (kstrtouint(buf, 0, &interval))
		return -EINVAL;
	mutex_lock(&data->lock);
	data->interval_ms = interval;
	mutex_unlock(&data->lock);
	return count;
}

static DEVICE_ATTR_RW(profile_index);
static DEVICE_ATTR_RW(profile_interval);

static int fdcvs_probe(struct platform_device *pdev)
{
	struct device *dev = &pdev->dev;
	struct fdcvs_data *pd;
	int ret;

	pd = devm_kzalloc(dev, sizeof(*pd), GFP_KERNEL);
	if (!pd)
		return -ENOMEM;
	ret = device_create_file(dev, &dev_attr_profile_index);
	if (ret) {
		dev_err(dev, "failed: create profile index entry\n");
		return ret;
	}
	ret = device_create_file(dev, &dev_attr_profile_interval);
	if (ret) {
		dev_err(dev, "failed: create profile interval entry\n");
		goto remove_index;
	}
	pd->qmp = qmp_get(dev);
	if (IS_ERR(pd->qmp)) {
		ret = PTR_ERR(pd->qmp);
		goto remove_interval;
	}
	mutex_init(&pd->lock);
	pd->requested = 0;
	pd->active = 0;
	pd->interval_ms = 250;
	pd->last_active = 0;
	pd->last_inactive = 0;
	platform_set_drvdata(pdev, pd);
	return 0;

remove_interval:
	device_remove_file(dev, &dev_attr_profile_interval);
remove_index:
	device_remove_file(dev, &dev_attr_profile_index);
	return ret;
}

static void fdcvs_remove(struct platform_device *pdev)
{
	struct fdcvs_data *data = platform_get_drvdata(pdev);

	device_remove_file(&pdev->dev, &dev_attr_profile_index);
	device_remove_file(&pdev->dev, &dev_attr_profile_interval);
	qmp_put(data->qmp);
}

static const struct of_device_id fdcvs_table[] = {
	{ .compatible = "qcom,fdcvs" },
	{ }
};
MODULE_DEVICE_TABLE(of, fdcvs_table);

static struct platform_driver fdcvs_driver = {
	.probe = fdcvs_probe,
	.remove = fdcvs_remove,
	.driver = {
		.name = "fdcvs",
		.of_match_table = fdcvs_table,
	},
};
module_platform_driver(fdcvs_driver);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR NX809J FDCVS reconstruction");
MODULE_AUTHOR("Coding-BR");
MODULE_VERSION("coding-br-qcom-fdcvs");
