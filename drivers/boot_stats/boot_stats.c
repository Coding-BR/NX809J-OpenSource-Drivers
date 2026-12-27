// SPDX-License-Identifier: GPL-2.0-only
/*
 * NX809J boot statistics reconstruction
 * Based on the Linux Foundation Qualcomm boot_stats driver (2013-2014)
 * and observations of the NX809J stock module. See the reconstruction notes.
 */
#ifdef BOOT_STATS_HOST_TEST
#include "tests/host_stubs.h"
#else
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/io.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_address.h>
#include <linux/printk.h>
#include <linux/types.h>
#endif

/* Layout inferred from the stock module's 32-bit MMIO accesses. */
struct nx_boot_stats {
	u32 bootloader_start;
	u32 bootloader_end;
	u32 bootloader_display;
	u32 bootloader_load_kernel;
};

static u32 mpm_counter_freq;

static int __init boot_stats_init(void)
{
	struct device_node *node;
	struct nx_boot_stats __iomem *stats;
	void __iomem *counter;
	u32 display;
	u32 load;
	int ret = -ENODEV;

	node = of_find_compatible_node(NULL, NULL, "qcom,msm-imem-boot_stats");
	if (!node) {
		pr_err("can't find qcom,msm-imem node\n");
		return -ENODEV;
	}
	stats = of_iomap(node, 0);
	of_node_put(node);
	if (!stats) {
		pr_err("boot_stats: Can't map imem\n");
		return -ENODEV;
	}

	node = of_find_compatible_node(NULL, NULL, "qcom,mpm2-sleep-counter");
	if (!node) {
		pr_err("mpm_counter: can't find DT node\n");
		goto unmap_stats;
	}
	if (of_property_read_u32(node, "clock-frequency", &mpm_counter_freq))
		goto put_counter_node;
	if (!of_get_address(node, 0, NULL, NULL))
		goto put_counter_node;
	counter = of_iomap(node, 0);
	if (!counter) {
		pr_err("mpm_counter: can't map counter base\n");
		goto put_counter_node;
	}
	of_node_put(node);

	pr_info("KPI: Bootloader start count = %u\n",
		readl_relaxed(&stats->bootloader_start));
	pr_info("KPI: Bootloader end count = %u\n",
		readl_relaxed(&stats->bootloader_end));
	/* The stock module subtracts the display count from the load count. */
	load = readl_relaxed(&stats->bootloader_load_kernel);
	display = readl_relaxed(&stats->bootloader_display);
	pr_info("KPI: Bootloader load kernel count = %u\n", load - display);
	pr_info("KPI: Kernel MPM timestamp = %u\n", readl_relaxed(counter));
	pr_info("KPI: Kernel MPM Clock frequency = %u\n", mpm_counter_freq);

	iounmap(counter);
	ret = 0;
	goto unmap_stats;

put_counter_node:
	of_node_put(node);
unmap_stats:
	iounmap(stats);
	return ret;
}

static void __exit boot_stats_exit(void)
{
	/* All mappings are released during initialization. */
}

module_init(boot_stats_init);
module_exit(boot_stats_exit);
MODULE_LICENSE("GPL");
MODULE_AUTHOR("Coding-BR");
MODULE_DESCRIPTION("MSM boot stats info driver");
MODULE_VERSION("coding-br-boot-stats-1");
