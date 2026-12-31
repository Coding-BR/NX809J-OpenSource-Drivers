void ufp_mac_exit(void)
{
	if (!ufp_tp_ops.single_tap_queue)
		return;
	cancel_delayed_work_sync(
		&ufp_tp_ops.single_tap_work);
	_flush_workqueue(ufp_tp_ops.single_tap_queue);
	destroy_workqueue(ufp_tp_ops.single_tap_queue);
	ufp_tp_ops.single_tap_queue = NULL;
	wakeup_source_remove(&tp_wakeup);
	ufp_tp_ops.pdev = NULL;
}
