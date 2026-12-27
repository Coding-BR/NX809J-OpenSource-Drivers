// SPDX-License-Identifier: GPL-2.0-only
/* Independent NX809J reconstruction. See references/nx809j-qcom-voltage-adj. */
#include <linux/debugfs.h>
#include <linux/device.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/platform_device.h>
#include <linux/regmap.h>
#include <linux/seq_file.h>
#include <linux/slab.h>
#include "qcom_voltage_adj.h"

#define OVERRIDE_REG 0x7151
#define GLOBAL_ENABLE 0x08
#define CPU_ENABLE 0x80
#define RAIL_INDEX_MASK 0x07

struct qvadj_data {
	struct mutex lock;
	u8 reserved[0x30 - sizeof(struct mutex)];
	struct regmap *regmap;
	struct dentry *debugfs;
};

static struct qvadj_data *pd;

int qvadj_get_cur_voltage_overrides(u8 *global_rails_index, u8 *cpu_rails_index)
{
	unsigned int value = 0;
	int ret = -EINVAL;

	if (!global_rails_index || !cpu_rails_index)
		return ret;

	mutex_lock(&pd->lock);
	ret = regmap_read(pd->regmap, OVERRIDE_REG, &value);
	if (ret < 0)
		pr_err("get current voltage overrides failed: %d\n", ret);
	mutex_unlock(&pd->lock);

	if (value & GLOBAL_ENABLE)
		*global_rails_index = value & RAIL_INDEX_MASK;
	else {
		*global_rails_index = 0;
		pr_err("get global rails overrides failed\n");
	}
	if (value & CPU_ENABLE)
		*cpu_rails_index = (value >> 4) & RAIL_INDEX_MASK;
	else {
		*cpu_rails_index = 0;
		pr_err("get cpu rails overrides failed\n");
	}
	return ret;
}
EXPORT_SYMBOL_GPL(qvadj_get_cur_voltage_overrides);

int qvadj_set_next_voltage_overrides(u8 global_rails_index, u8 cpu_rails_index)
{
	int ret;

	if ((global_rails_index | cpu_rails_index) >= 8) {
		pr_err("set next voltage overrides failed. Invalid argument\n");
		return -EINVAL;
	}
	mutex_lock(&pd->lock);
	ret = regmap_write(pd->regmap, OVERRIDE_REG,
			   global_rails_index | (cpu_rails_index << 4) |
			   GLOBAL_ENABLE | CPU_ENABLE);
	if (ret < 0)
		pr_err("set next voltage overrides failed: %d\n", ret);
	mutex_unlock(&pd->lock);
	return ret;
}
EXPORT_SYMBOL_GPL(qvadj_set_next_voltage_overrides);

static int qvadj_set_overrides(void *unused, u64 value)
{
	int ret;

	mutex_lock(&pd->lock);
	ret = regmap_write(pd->regmap, OVERRIDE_REG, (u8)value | GLOBAL_ENABLE | CPU_ENABLE);
	if (ret < 0)
		pr_err("set next voltage overrides failed: %d\n", ret);
	mutex_unlock(&pd->lock);
	return 0;
}

static int qvadj_get_overrides_show(struct seq_file *seq, void *unused)
{
	u8 global = 0, cpu = 0;

	qvadj_get_cur_voltage_overrides(&global, &cpu);
	seq_printf(seq, "CPUSS rails index: %u\n", cpu);
	seq_printf(seq, "Global rails index: %u\n", global);
	return 0;
}
DEFINE_SHOW_ATTRIBUTE(qvadj_get_overrides);
DEFINE_DEBUGFS_ATTRIBUTE(qvadj_set_overrides_fops, NULL, qvadj_set_overrides, "%llu\n");

static int qvadj_probe(struct platform_device *pdev)
{
	struct regmap *regmap;
	struct dentry *root;

	pd = devm_kzalloc(&pdev->dev, sizeof(*pd), GFP_KERNEL);
	if (!pd)
		return -ENOMEM;
	regmap = dev_get_regmap(pdev->dev.parent, NULL);
	if (!regmap)
		return -ENODEV;
	root = debugfs_create_dir("qcom_voltage_adj", NULL);
	debugfs_create_file("get_overrides", 0400, root, NULL,
			    &qvadj_get_overrides_fops);
	debugfs_create_file("set_overrides", 0600, root, NULL,
			    &qvadj_set_overrides_fops);
	pd->regmap = regmap;
	pd->debugfs = root;
	mutex_init(&pd->lock);
	platform_set_drvdata(pdev, pd);
	return 0;
}

static void qvadj_remove(struct platform_device *pdev)
{
	struct qvadj_data *data = platform_get_drvdata(pdev);

	debugfs_remove(data->debugfs);
}

static const struct of_device_id qvadj_table[] = {
	{ .compatible = "qcom,vadj" },
	{ }
};
MODULE_DEVICE_TABLE(of, qvadj_table);

static struct platform_driver qvadj_driver = {
	.probe = qvadj_probe,
	.remove = qvadj_remove,
	.driver = {
		.name = "qcom_voltage_adj",
		.of_match_table = qvadj_table,
	},
};
module_platform_driver(qvadj_driver);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR NX809J voltage adjustment reconstruction");
MODULE_AUTHOR("Coding-BR");
MODULE_VERSION("coding-br-qcom-voltage-adj");
