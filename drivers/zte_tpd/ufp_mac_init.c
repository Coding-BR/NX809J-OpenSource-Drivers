// SPDX-License-Identifier: GPL-2.0-only
int ufp_mac_init(void)
{
	struct platform_device *pdev;
	struct workqueue_struct *wq;

	wq = alloc_workqueue("%s", 0x6000a, 1, "single_tap_cancel");
	if (!wq)
		return -ENOMEM;
	ufp_tp_ops.single_tap_queue = wq;
	INIT_DELAYED_WORK(&ufp_tp_ops.single_tap_work, ufp_single_tap_work);
	ufp_tp_ops.single_tap_pending = 0;
	wakeup_source_add(&tp_wakeup);
	init_completion(&ufp_tp_ops.gesture_complete);
	ufp_tp_ops.field_a0 = 0;
	ufp_tp_ops.field_a1 = 0;
	ufp_tp_ops.field_a2 = 0;

	pdev = *(struct platform_device **)(tpd_cdev + 0xdd0);
	if (pdev)
		ufp_tp_ops.pdev = pdev;
	return 0;
}
