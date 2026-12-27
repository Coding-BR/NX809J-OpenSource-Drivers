// SPDX-License-Identifier: GPL-2.0-only
void tpd_probe_work_init(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	INIT_DELAYED_WORK(&ztp->probe_work, ztp_probe_work);
}
