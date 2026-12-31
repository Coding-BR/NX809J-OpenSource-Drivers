// SPDX-License-Identifier: GPL-2.0-only
#include <linux/slab.h>
#include "defs.h"

extern int syna_tcm_allocate_device(struct tcm_dev **out,
		struct tcm_hw_platform *platform, struct syna_tcm *owner);
extern void syna_ts_register_for_panel_events(struct syna_tcm *tcm);

int syna_dev_probe(struct platform_device *pdev)
{
	struct syna_hw_interface *hw = dev_get_platdata(&pdev->dev);
	struct device *parent;
	struct syna_tcm *tcm;
	struct tcm_dev *dev = NULL;
	struct tcm_timings timings = {};
	struct ztp_device *tpd;
	int ret;

	if (!hw)
		return -EINVAL;
	parent = syna_request_managed_device();
	if (!parent)
		return -ENOMEM;
	tcm = devm_kzalloc(parent, sizeof(*tcm), GFP_KERNEL);
	if (!tcm)
		return -ENOMEM;
	init_completion(&tcm->reflash_ready);
	ret = syna_tcm_allocate_device(&dev, &hw->tcm_platform, tcm);
	if (ret < 0 || !dev)
		return ret;
	tcm->tcm_dev = dev;
	tcm->pdev = pdev;
	tcm->hw_if = hw;
	timings.value_00 = hw->command_timeout_ms;
	timings.value_04 = hw->command_polling_ms;
	timings.value_08 = hw->command_turnaround_us[0];
	timings.value_0c = hw->command_turnaround_us[1];
	timings.value_10 = hw->command_retry_ms;
	memcpy(timings.reserved_14, hw->flash_access_delay_us, sizeof(timings.reserved_14));
	timings.value_20 = hw->fw_switch_delay_ms;
	timings.value_24 = hw->reset_delay_ms;
	ret = syna_tcm_config_timings(dev, &timings, 0, 0xffff);
	if (ret < 0)
		goto remove_device;

	tcm->event_data.lock_depth = 0;
	tcm->event_data.data = NULL;
	tcm->event_data.size = 0;
	tcm->event_data.length = 0;
	mutex_init(&tcm->event_data.mutex);
	mutex_init(&tcm->input_mutex);
	tcm->power_state = 0;
	tcm->lowpwr_gesture_available = 1;
	tcm->connected = 0;
	tcm->connect = syna_dev_connect;
	tcm->disconnect = syna_dev_disconnect;
	tcm->set_up_app_fw = syna_dev_set_up_app_fw;
	tcm->resume = syna_dev_resume;
	tcm->suspend = syna_dev_suspend;
	tcm->frame_storage = kmalloc(204800, GFP_KERNEL);
	mutex_init(&tcm->frame_mutex);
	init_waitqueue_head(&tcm->frame_wait);
	tcm->frame_available = 0;
	tcm->misc.minor = MISC_DYNAMIC_MINOR;
	tcm->misc.name = "input_agent";
	tcm->misc.fops = &zte_fops;
	tcm->misc.parent = NULL;
	ret = misc_register(&tcm->misc);
	if (ret)
		return ret;
	platform_set_drvdata(pdev, tcm);
	device_set_wakeup_capable(&pdev->dev, true);
	device_wakeup_enable(&pdev->dev);
	ret = syna_dev_connect(tcm);
	if (ret < 0)
		goto release_buffers;
	ret = syna_cdev_create(tcm, pdev);
	if (ret < 0)
		goto disconnect;
	if (syna_sysfs_create_dir(tcm, pdev) < 0) {
		syna_cdev_remove(tcm);
		ret = -ENOTDIR;
		goto disconnect;
	}
	syna_ts_register_for_panel_events(tcm);
	tpd = tpd_zlog_device();
	tpd->resume_cb = tpd_goodix_ts_resume;
	tpd->pm_context = tcm;
	tpd->suspend_cb = tpd_goodix_ts_suspend;
	init_completion(&tcm->pm_resume_completion);
	tcm->pm_resume_wait_enabled = 0;
	tcm->helper_pending = 0;
	tcm->workqueue = alloc_workqueue("%s", 393226, 1, "synaptics_tcm_helper");
	INIT_WORK(&tcm->helper_work, syna_dev_helper_work);
	tcm->touch_level_middle = 2;
	tcm->touch_level_high = 2;
	tcm->display_rotation = 2;
	tcm->default_report_rate = 1;
	tcm->touch_level_low = 2;
	tcm->boot_mode = zte_get_boot_mode();
	printk("\0016[info ] %s: Boot mode %u\n", "syna_dev_probe", tcm->boot_mode);
	tcm->reflash_initialized = 1;
	tpd->syna_probe_flag_001d = 1;
	tpd->syna_probe_flag_0446 = 1;
	if (!completion_done(&tcm->reflash_ready))
		complete(&tcm->reflash_ready);
	return 0;

disconnect:
	syna_dev_disconnect(tcm);
release_buffers:
	kfree(tcm->frame_storage);
	if (tcm->event_data.data) {
		parent = syna_request_managed_device();
		if (parent)
			devm_kfree(parent, tcm->event_data.data);
	}
	tcm->event_data.size = 0;
	tcm->event_data.length = 0;
	tcm->event_data.lock_depth = 0;
remove_device:
	syna_tcm_remove_device(dev);
	return ret;
}
