// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (c) 2021, The Linux Foundation. All rights reserved.
 * Copyright (c) 2021-2023, Qualcomm Innovation Center, Inc. All rights reserved.
 */

#define pr_fmt(fmt) "%s:%s " fmt, KBUILD_MODNAME, __func__

#include <linux/devfreq.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>
#include <linux/pm_opp.h>
#include <linux/pm_qos.h>
#include <linux/slab.h>
#include <linux/thermal.h>
#include <linux/workqueue.h>

#define MAX_RETRY_CNT 20
#define RETRY_DELAY msecs_to_jiffies(1000)
#define DEVFREQ_CDEV_NAME "gpu"
#define DEVFREQ_CDEV "qcom-devfreq-cdev"

struct devfreq_cdev_device {
	struct device_node *np;
	struct device *dev;
	struct device *df_dev;
	unsigned long *freq_table;
	int cur_state;
	int max_state;
	int retry_cnt;
	struct dev_pm_qos_request qos_max_freq_req;
	struct thermal_cooling_device *cdev;
};

static int devfreq_cdev_set_state(struct thermal_cooling_device *cdev,
					unsigned long state)
{
	struct devfreq_cdev_device *cdev_data = cdev->devdata;
	int ret = 0;
	unsigned long freq = ULONG_MAX;

	if (state > cdev_data->max_state)
		return -EINVAL;
	if (state == cdev_data->cur_state)
		return 0;
	freq = cdev_data->freq_table[state];
	pr_debug("cdev:%s Limit:%lu\n", cdev->type, freq);
	ret = dev_pm_qos_update_request(&cdev_data->qos_max_freq_req, freq);
	if (ret < 0) {
		dev_err(cdev_data->dev, "Error placing qos request:%lu. cdev:%s err:%d\n",
				freq, cdev->type, ret);
		return ret;
	}
	cdev_data->cur_state = state;

	return 0;
}

static int devfreq_cdev_get_state(struct thermal_cooling_device *cdev,
					unsigned long *state)
{
	struct devfreq_cdev_device *cdev_data = cdev->devdata;

	*state = cdev_data->cur_state;
	return 0;
}

static int devfreq_cdev_get_max_state(struct thermal_cooling_device *cdev,
					unsigned long *state)
{
	struct devfreq_cdev_device *cdev_data = cdev->devdata;

	*state = cdev_data->max_state;
	return 0;
}

static struct thermal_cooling_device_ops devfreq_cdev_ops = {
	.set_cur_state = devfreq_cdev_set_state,
	.get_cur_state = devfreq_cdev_get_state,
	.get_max_state = devfreq_cdev_get_max_state,
};

static int devfreq_cdev_probe(struct platform_device *pdev)
{
	struct device *dev = &pdev->dev;
	struct devfreq_cdev_device *cdev_data;
	struct platform_device *df_pdev;
	struct device_link *link;
	struct dev_pm_opp *opp;
	unsigned long freq = ULONG_MAX;
	unsigned long *freq_table;
	int ret, freq_ct, i;

	cdev_data = devm_kzalloc(dev, sizeof(*cdev_data), GFP_KERNEL);
	if (!cdev_data)
		return -ENOMEM;
	cdev_data->dev = dev;
	cdev_data->np = of_parse_phandle(pdev->dev.of_node, "qcom,devfreq", 0);
	df_pdev = of_find_device_by_node(cdev_data->np);
	if (!df_pdev)
		return -ENODEV;
	link = device_link_add(cdev_data->dev, &df_pdev->dev, DL_FLAG_AUTOPROBE_CONSUMER);
	put_device(&df_pdev->dev);
	if (!link) {
		dev_err(cdev_data->dev, "add gpu device_link fail\n");
		return -ENODEV;
	}
	if (link->status == DL_STATE_DORMANT)
		return -EPROBE_DEFER;
	cdev_data->df_dev = &df_pdev->dev;
	freq_ct = dev_pm_opp_get_opp_count(cdev_data->df_dev);
	freq_table = devm_kcalloc(cdev_data->dev, freq_ct, sizeof(*freq_table), GFP_KERNEL);
	if (!freq_table)
		return -ENOMEM;
	for (i = 0, freq = ULONG_MAX; i < freq_ct; i++, freq--) {
		opp = dev_pm_opp_find_freq_floor(cdev_data->df_dev, &freq);
		if (IS_ERR(opp))
			return PTR_ERR(opp);
		dev_pm_opp_put(opp);
		freq_table[i] = DIV_ROUND_UP(freq, 1000);
	}
	cdev_data->max_state = freq_ct - 1;
	cdev_data->freq_table = freq_table;
	ret = dev_pm_qos_add_request(cdev_data->df_dev, &cdev_data->qos_max_freq_req,
				     DEV_PM_QOS_MAX_FREQUENCY,
				     PM_QOS_MAX_FREQUENCY_DEFAULT_VALUE);
	if (ret < 0)
		goto qos_exit;
	cdev_data->cdev = thermal_cooling_device_register(DEVFREQ_CDEV_NAME,
							  cdev_data, &devfreq_cdev_ops);
	if (IS_ERR(cdev_data->cdev)) {
		ret = PTR_ERR(cdev_data->cdev);
		dev_err(cdev_data->dev, "Cdev register failed for gpu, ret:%d\n", ret);
		cdev_data->cdev = NULL;
		goto qos_exit;
	}
	platform_set_drvdata(pdev, cdev_data);
	return 0;

qos_exit:
	dev_pm_qos_remove_request(&cdev_data->qos_max_freq_req);
	return ret;
}

static void devfreq_cdev_remove(struct platform_device *pdev)
{
	struct devfreq_cdev_device *cdev_data = platform_get_drvdata(pdev);

	if (cdev_data->cdev) {
		thermal_cooling_device_unregister(cdev_data->cdev);
		dev_pm_qos_remove_request(&cdev_data->qos_max_freq_req);
	}
}

static const struct of_device_id devfreq_cdev_match[] = {
	{.compatible = "qcom,devfreq-cdev"},
	{}
};

static struct platform_driver devfreq_cdev_driver = {
	.probe          = devfreq_cdev_probe,
	.remove         = devfreq_cdev_remove,
	.driver         = {
		.name   = DEVFREQ_CDEV,
		.of_match_table = devfreq_cdev_match,
	},
};

static int __init devfreq_cdev_init(void)
{
	return platform_driver_register(&devfreq_cdev_driver);
}
module_init(devfreq_cdev_init);

static void __exit devfreq_cdev_exit(void)
{
	platform_driver_unregister(&devfreq_cdev_driver);
}
module_exit(devfreq_cdev_exit);

MODULE_DESCRIPTION("Qualcomm Technologies, Inc. devfreq cooling device driver");
MODULE_LICENSE("GPL");

MODULE_AUTHOR("Coding-BR");
MODULE_VERSION("coding-br-qti-devfreq-cdev");
