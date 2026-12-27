// SPDX-License-Identifier: GPL-2.0-only
void ufp_report_lcd_state(void)
{
	struct platform_device *pdev = ufp_tp_ops.pdev;
	char *env[2];

	if (!pdev) {
		pr_err("tpd: LCD notification device unavailable\n");
		return;
	}
	env[0] = "aod=true";
	env[1] = NULL;
	pr_info("tpd: sending LCD notification\n");
	if (kobject_uevent_env(&pdev->dev.kobj, KOBJ_CHANGE, env))
		pr_err("tpd: LCD notification failed\n");
}
EXPORT_SYMBOL(ufp_report_lcd_state);
