// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_dev_remove(struct platform_device *pdev)
{
	struct syna_tcm *tcm = platform_get_drvdata(pdev);
	struct device *dev;
	void *frame;

	if (!tcm) {
		printk("\0014[warn ] %s: Invalid handle to remove\n", "syna_dev_remove");
		return;
	}
	printk("\0016[info ] %s: enter\n", "syna_dev_remove");
	cancel_work_sync(&tcm->helper_work);
	flush_workqueue(tcm->workqueue);
	destroy_workqueue(tcm->workqueue);
	if (active_panel && tcm->panel_cookie)
		panel_event_notifier_unregister(tcm->panel_cookie);
	syna_sysfs_remove_dir(tcm);
	syna_cdev_remove(tcm);
	syna_dev_disconnect(tcm);
	if (tcm->managed_buffer) {
		dev = syna_request_managed_device();
		if (dev)
			devm_kfree(dev, tcm->managed_buffer);
		else
			printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_free");
	}
	if (tcm->event_data.lock_depth)
		printk("\0013[error] %s: Buffer still in used, %d references\n",
		       "syna_tcm_buf_release", tcm->event_data.lock_depth);
	dev = syna_request_managed_device();
	if (dev) {
		if (tcm->event_data.data)
			devm_kfree(dev, tcm->event_data.data);
	} else {
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_free");
	}
	frame = tcm->frame_storage;
	tcm->event_data.size = 0;
	tcm->event_data.length = 0;
	tcm->event_data.lock_depth = 0;
	kfree(frame);
	syna_tcm_remove_device(tcm->tcm_dev);
}
