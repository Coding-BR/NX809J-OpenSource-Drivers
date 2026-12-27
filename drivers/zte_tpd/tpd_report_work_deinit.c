// SPDX-License-Identifier: GPL-2.0-only
void tpd_report_work_deinit(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;
	unsigned int i;

	for (i = 0; i < ARRAY_SIZE(ztp->edge_release); ++i)
		cancel_delayed_work_sync(&ztp->edge_release[i]);
}
