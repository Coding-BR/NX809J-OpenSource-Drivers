// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void zte_touch_shutdown(struct platform_device *pdev)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	struct ztp_device *work_dev;

	pr_info("tpd: end %s, %d\n", __func__, 2912);
	if (dev->shutdown_cb)
		dev->shutdown_cb(dev);
	work_dev = (struct ztp_device *)tpd_cdev;
	pr_info("tpd: %s enter", "tpd_workqueue_deinit");
	tpd_report_work_deinit();
	tpd_resume_work_deinit();
	dev = (struct ztp_device *)tpd_cdev;
	pr_info("tpd: %s enter", "tpd_probe_work_deinit");
	cancel_delayed_work_sync(&dev->probe_work);
	dev = (struct ztp_device *)tpd_cdev;
	pr_info("tpd: %s enter", "zlog_register_work_deinit");
	cancel_delayed_work_sync(&dev->zlog_register_work);
	vfree(dev->ztp_zlog_buffer);
	dev->ztp_zlog_buffer = NULL;
	cancel_delayed_work_sync(&work_dev->ghost_work);
}
