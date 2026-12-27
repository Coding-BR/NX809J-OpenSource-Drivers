// SPDX-License-Identifier: GPL-2.0-only
int tpd_report_work_init(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	static const work_func_t callbacks[] = {
		tpd_id0_report_work, tpd_id1_report_work, tpd_id2_report_work,
		tpd_id3_report_work, tpd_id4_report_work, tpd_id5_report_work,
		tpd_id6_report_work, tpd_id7_report_work, tpd_id8_report_work,
		tpd_id9_report_work,
	};
	unsigned int i;

	static_assert(ARRAY_SIZE(callbacks) == ARRAY_SIZE(ztp->edge_release));
	ztp->report_queue = alloc_ordered_workqueue("tpd_report_wq", WQ_MEM_RECLAIM);
	if (!ztp->report_queue)
		return -ENOMEM;
	for (i = 0; i < ARRAY_SIZE(callbacks); ++i)
		INIT_DELAYED_WORK(&ztp->edge_release[i], callbacks[i]);
	return 0;
}
