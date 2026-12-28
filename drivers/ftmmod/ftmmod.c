// SPDX-License-Identifier: GPL-2.0-only
/*
 * NX809J FTM module reconstructed from the local ARM64 object.
 * Firmware and mapped-memory interfaces are inferred. Offline review only.
 */
#include <linux/io.h>
#include <linux/init.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_address.h>
#include <linux/platform_device.h>
#include <linux/sysfs.h>
#include <asm/barrier.h>
#include <asm/pgtable-prot.h>

/* The vendor interfaces are not declared by the available kernel headers. */
extern int is_secboot_device(void);
extern int qcom_scm_qseecom_call(u32 command, void *request, u32 count);

static bool ftm_initialized;
static void __iomem *ftm_imem;
static void __iomem *ftm_golden_copy;

/* The stock SCM provider reads through 0x57 and writes through 0x6f. */
struct ftm_qsee_request {
	u32 command, reserved;
	u64 argument;
	u64 padding[9];
	u32 status, reserved_status;
	u64 status_high;
	u64 response_tail;
};
static_assert(offsetof(struct ftm_qsee_request, status) == 0x58);
static_assert(offsetof(struct ftm_qsee_request, status_high) == 0x60);
static_assert(offsetof(struct ftm_qsee_request, response_tail) == 0x68);
static_assert(sizeof(struct ftm_qsee_request) == 0x70);

static ssize_t show_secboot_status(struct device *dev,
				   struct device_attribute *attr, char *buf)
{
	return snprintf(buf, 0x1000, "%d\n", is_secboot_device());
}

static ssize_t show_simlock_status(struct device *dev,
				   struct device_attribute *attr, char *buf)
{
	struct ftm_qsee_request req = {
		.command = 2,
		.argument = ftm_initialized ? 0x58030 : 0x30,
	};
	u64 status = 0;
	int ret = qcom_scm_qseecom_call(0x02000807, &req, 1);

	if (!ret)
		status = req.status | (req.status_high << 32);
	else
		pr_err("read row %d failed, err code = %d\n", 6, ret);
	pr_info("%s: simlock_fuse_status = %16llx\n", __func__, status);
	return snprintf(buf, 0x1000, "%d\n", (status & 0xc0000000) == 0xc0000000);
}

static ssize_t show_permission_status(struct device *dev,
				      struct device_attribute *attr, char *buf)
{
	pr_info("Not be supported for reading e-fus permission status\n");
	return snprintf(buf, 0x1000, "%d\n", 0);
}

static ssize_t show_efs_recovery(struct device *dev,
				 struct device_attribute *attr, char *buf)
{
	u32 value;

	pr_info("%s: e\n", __func__);
	if (!ftm_golden_copy)
		return -EFAULT;
	value = __raw_readl(ftm_golden_copy + 4);
	return snprintf(buf, 0x1000, "%d\n", value);
}

static ssize_t store_efs_recovery(struct device *dev,
				  struct device_attribute *attr,
				  const char *buf, size_t count)
{
	int value = 0;

	pr_info("%s: e\n", __func__);
	if (!ftm_golden_copy)
		return -EFAULT;
	sscanf(buf, "%d", &value);
	pr_info("%s: efs_recovery_enable: %d\n", __func__, value);
	__raw_writel(!!value, ftm_golden_copy + 4);
	dsb(sy);
	pr_info("%s: x\n", __func__);
	return count;
}

static DEVICE_ATTR(secboot_status, 0444, show_secboot_status, NULL);
static DEVICE_ATTR(simlock_status, 0444, show_simlock_status, NULL);
static DEVICE_ATTR(perm_status, 0444, show_permission_status, NULL);
static DEVICE_ATTR(efs_recovery, 0644, show_efs_recovery, store_efs_recovery);
static struct attribute *ftm_attrs[] = {
	&dev_attr_secboot_status.attr, &dev_attr_simlock_status.attr,
	&dev_attr_perm_status.attr, &dev_attr_efs_recovery.attr, NULL,
};
static const struct attribute_group ftm_attr_grp = {
	.name = "zte_ftm",
	.attrs = ftm_attrs,
};

static int __init ftm_probe(struct platform_device *pdev)
{
	struct device_node *node;
	unsigned long prot;
	int ret;

	pr_info("%s: e\n", __func__);
	node = of_find_compatible_node(NULL, NULL, "qcom,msm-imem-efs-golden-copy");
	if (!node) {
		pr_err("unable to find DT imem golden copy node\n");
	} else {
		ftm_golden_copy = of_iomap(node, 0);
		if (!ftm_golden_copy)
			pr_err("unable to map imem golden copyoffset\n");
	}
	ftm_initialized = true;
	prot = arm64_use_ng_mappings ? 0x68000000000f13UL : 0x68000000000713UL;
	ftm_imem = ioremap_prot(0x58000, 0x1000, prot);
	if (!ftm_imem) {
		pr_err("%s: failed to map memory\n", __func__);
		return -ENOMEM;
	}
	ret = sysfs_create_group(&pdev->dev.kobj, &ftm_attr_grp);
	if (ret)
		pr_err("cannot create sysfs group err: %d\n", ret);
	else
		pr_info("%s: x\n", __func__);
	return ret;
}

static void ftm_remove(struct platform_device *pdev)
{
	pr_info("%s: e\n", __func__);
	pr_info("%s: x\n", __func__);
}

static struct platform_device ftm_dev = {
	.name = "zte_ftm",
	.id = -1,
};
static struct platform_driver ftm_driver = {
	.remove = ftm_remove,
	.driver = { .name = "zte_ftm" },
};

static int __init ftm_init(void)
{
	int ret;

	pr_info("%s: e\n", __func__);
	ret = platform_device_register(&ftm_dev);
	if (ret) {
		pr_err("platform_device_register error: %d\n", ret);
		return -ENODEV;
	}
	ret = __platform_driver_probe(&ftm_driver, ftm_probe, THIS_MODULE);
	if (ret)
		pr_err("platform_driver_probe error: %d\n", ret);
	else
		pr_info("%s: x\n", __func__);
	return ret;
}

static void __exit ftm_exit(void)
{
	platform_driver_unregister(&ftm_driver);
	platform_device_unregister(&ftm_dev);
}
module_init(ftm_init);
module_exit(ftm_exit);
MODULE_INFO(built_with, "DDK");
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("ZTE FTM Driver Ver %s1.0");
