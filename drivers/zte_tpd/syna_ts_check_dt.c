// SPDX-License-Identifier: GPL-2.0-only
#include <linux/of.h>
#include <drm/drm_panel.h>
#include <linux/err.h>
#include "defs.h"

int syna_ts_check_dt(struct device *dev)
{
	struct device_node *node;
	struct drm_panel *panel;
	int count, i, ret = -EPERM;

	if (!dev)
		return -ENODEV;
	count = of_count_phandle_with_args(dev->of_node, "panel", NULL);
	if (count < 1)
		return -ENODEV;

	for (i = 0; i < count; i++) {
		node = of_parse_phandle(dev->of_node, "panel", i);
		if (node)
			printk("\0016[info ] %s: %s: node = %s", __func__, __func__, node->name);
		panel = of_drm_find_panel(node);
		if (!IS_ERR_OR_NULL(panel) && node) {
			strncpy(DEVICE_NODE_NAME, node->name, sizeof(DEVICE_NODE_NAME));
			active_panel = panel;
			of_node_put(node);
			return 0;
		}
		if (node)
			of_node_put(node);
		if (PTR_ERR_OR_ZERO(panel) == -ENODEV || !panel) {
			ret = -ENODEV;
			printk("\0016[info ] %s: %s: no device!", __func__, __func__);
		} else if (PTR_ERR_OR_ZERO(panel) == -EPROBE_DEFER) {
			ret = -EPROBE_DEFER;
			printk("\0016[info ] %s: %s: device has not been probed yet", __func__, __func__);
		}
	}
	return ret;
}
