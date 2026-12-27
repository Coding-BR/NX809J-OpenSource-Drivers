// SPDX-License-Identifier: GPL-2.0-only
void tpd_workqueue_deinit(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	if (!ztp->control_queue)
		return;
	cancel_delayed_work_sync(&ztp->probe_work);
	tpd_resume_work_deinit();
	tpd_report_work_deinit();
	cancel_delayed_work_sync(&ztp->ghost_work);
	zlog_register_work_deinit();
	destroy_workqueue(ztp->report_queue);
	ztp->report_queue = NULL;
	destroy_workqueue(ztp->control_queue);
	ztp->control_queue = NULL;
}
