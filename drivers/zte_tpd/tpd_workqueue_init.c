// SPDX-License-Identifier: GPL-2.0-only
int tpd_workqueue_init(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	int ret;

	ztp->control_queue = alloc_ordered_workqueue("tpd_wq", WQ_MEM_RECLAIM);
	if (!ztp->control_queue)
		return -ENOMEM;
	ret = tpd_report_work_init();
	if (ret) {
		destroy_workqueue(ztp->control_queue);
		ztp->control_queue = NULL;
		return ret;
	}
	INIT_DELAYED_WORK(&ztp->probe_work, ztp_probe_work);
	tpd_resume_work_init();
	zlog_register_work_init();
	INIT_DELAYED_WORK(&ztp->ghost_work, tp_ghost_check_work);
	return 0;
}
