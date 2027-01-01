// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

static inline bool ztp_read_u32(struct device_node *node, const char *name,
				u32 *value)
{
	return of_property_read_variable_u32_array(node, name, value, 1, 0) >= 0;
}

static __always_inline void ztp_read_touch_properties(struct ztp_device *ztp,
				      struct device_node *node)
{
	u32 value;

	ztp->algo_open = !!of_find_property(node, "zte,tp_algo", NULL);
	ztp->edge_enabled = !!of_find_property(node, "zte,tp_long_press", NULL);
	if (ztp->edge_enabled) {
		if (ztp_read_u32(node, "zte,tp_long_press_timer", &value))
			ztp->edge_replay_ms = value;
		if (ztp_read_u32(node, "zte,tp_long_press_left_v", &value))
			ztp->long_press_pixels[0] = value;
		if (ztp_read_u32(node, "zte,tp_long_press_right_v", &value))
			ztp->long_press_pixels[1] = value;
		if (ztp_read_u32(node, "zte,tp_long_press_left_h", &value))
			ztp->long_press_pixels[2] = value;
		if (ztp_read_u32(node, "zte,tp_long_press_right_h", &value))
			ztp->long_press_pixels[3] = value;
	}

	ztp->ghost_enabled = !!of_find_property(node, "zte,ghost_check_config", NULL);
	if (ztp->ghost_enabled) {
		ztp->ghost_single_time = ztp_read_u32(node, "zte,ghost_check_single_time", &value) ? value : 25;
		ztp->ghost_multi_time = ztp_read_u32(node, "zte,ghost_check_multi_time", &value) ? value : 20;
		ztp->ghost_single_count = ztp_read_u32(node, "zte,ghost_check_single_count", &value) ? value : 5;
		ztp->ghost_multi_count = ztp_read_u32(node, "zte,ghost_check_multi_count", &value) ? value : 8;
		ztp->ghost_start_time = ztp_read_u32(node, "zte,ghost_check_start_time", &value) ? value : 35;
		ztp->ghost_ignore_id = ztp_read_u32(node, "zte,ghost_check_ignore_id", &value) ? value : (u32)-1;
		ztp->ghost_margin = ztp_read_u32(node, "zte,ghost_check_ignore_edge_area", &value) ? value : 5121;
		ztp->ghost_inner = ztp_read_u32(node, "zte,ghost_check_ignore_corner_x", &value) ? value : 801;
		ztp->ghost_outer = ztp_read_u32(node, "zte,ghost_check_ignore_corner_y", &value) ? value : 801;
	} else {
		ztp->ghost_single_time = 25;
		ztp->ghost_multi_time = 20;
		ztp->ghost_single_count = 5;
		ztp->ghost_multi_count = 8;
		ztp->ghost_start_time = 35;
		ztp->ghost_ignore_id = (u32)-1;
		ztp->ghost_margin = 3201;
		ztp->ghost_inner = 801;
		ztp->ghost_outer = 801;
	}

	if (ztp_read_u32(node, "zte,tp_jitter_check", &value)) {
		ztp->edge_jitter = value;
		if (ztp->edge_jitter && ztp_read_u32(node, "zte,tp_jitter_timer", &value))
			ztp->jitter_timer = value;
	}
	if (ztp_read_u32(node, "zte,tp_edge_click_suppression_pixel", &value)) {
		ztp->click_pixel = value;
		ztp->limit_left = ztp->click_pixel;
		ztp->limit_right = ztp->click_pixel;
		ztp->limit_top = ztp->click_pixel;
		ztp->limit_bottom = ztp->click_pixel;
	}
	ztp->ufp_enabled = !!of_find_property(node, "zte,ufp_enable", NULL);
	if (ztp->ufp_enabled) {
		if (ztp_read_u32(node, "zte,ufp_circle_center_x", &value))
			ztp->ufp_center_x = value;
		if (ztp_read_u32(node, "zte,ufp_circle_center_y", &value))
			ztp->ufp_center_y = value;
		if (ztp_read_u32(node, "zte,ufp_circle_radius", &value))
			ztp->ufp_radius = value;
	}
}

static __always_inline void ztp_create_proc_entries(void)
{
	tpd_proc_dir = proc_mkdir("touchscreen", NULL);
	if (!tpd_proc_dir) {
		pr_warn("tpd: cannot create touchscreen proc directory\n");
		return;
	}
#define ZTP_CREATE_PROC(name, ops) do { \
	if (!proc_create(name, 0664, tpd_proc_dir, &ops)) \
		pr_warn("tpd: cannot create proc entry %s\n", name); \
} while (0)
	ZTP_CREATE_PROC("ts_information", proc_ops_tp_module_Info);
	ZTP_CREATE_PROC("wake_gesture", proc_ops_wake_gesture);
	ZTP_CREATE_PROC("smart_cover", proc_ops_smart_cover);
	ZTP_CREATE_PROC("glove_mode", proc_ops_glove);
	ZTP_CREATE_PROC("FW_upgrade", proc_ops_tpfwupgrade);
	ZTP_CREATE_PROC("suspend", proc_ops_suspend);
	ZTP_CREATE_PROC("headset_state", proc_ops_headset_state);
	ZTP_CREATE_PROC("rotation_limit_level", proc_ops_rotation_limit_level);
	ZTP_CREATE_PROC("mRotation", proc_ops_mrotation);
	ZTP_CREATE_PROC("single_tap", proc_ops_single_tap);
	ZTP_CREATE_PROC("single_aod", proc_ops_single_aod);
	ZTP_CREATE_PROC("single_game", proc_ops_single_game);
	ZTP_CREATE_PROC("get_noise", proc_ops_get_noise);
	ZTP_CREATE_PROC("edge_report_limit", proc_ops_edge_report_limit);
	ZTP_CREATE_PROC("one_key", proc_ops_onekey);
	ZTP_CREATE_PROC("play_game", proc_ops_playgame);
	ZTP_CREATE_PROC("tp_report_rate", proc_ops_tp_report_rate);
	ZTP_CREATE_PROC("follow_hand_level", proc_ops_follow_hand_level);
	ZTP_CREATE_PROC("stability_level", proc_ops_stability_level);
	ZTP_CREATE_PROC("sensibility", proc_ops_sensibility_level);
	ZTP_CREATE_PROC("game_partition", proc_ops_game_partition);
	ZTP_CREATE_PROC("pen_only", proc_ops_pen_only);
	ZTP_CREATE_PROC("finger_lock_flag", proc_ops_finger_lock_flag);
	ZTP_CREATE_PROC("tp_self_test", proc_ops_tp_self_test);
	ZTP_CREATE_PROC("tp_palm_mode", proc_ops_palm_mode);
	ZTP_CREATE_PROC("fold_state", proc_ops_fold_state);
	ZTP_CREATE_PROC("fake_sleep", proc_ops_fake_sleep);
	ZTP_CREATE_PROC("screen_off_awake", proc_ops_screen_off_awake);
	ZTP_CREATE_PROC("zlog_debug", proc_ops_zlog_debug);
	ZTP_CREATE_PROC("ghost_debug", proc_ops_ghost_debug);
	ZTP_CREATE_PROC("BBAT_test", proc_ops_BBAT_test);
	ZTP_CREATE_PROC("tp_test", proc_ops_tp_test);
	ZTP_CREATE_PROC("frame_data", proc_ops_frame_data);
#undef ZTP_CREATE_PROC
}

int zte_touch_probe(struct platform_device *pdev)
{
	struct ztp_device *ztp;

	pr_notice("tpd: enter %s, %d\n", __func__, 2858);
	ztp = devm_kzalloc(&pdev->dev, sizeof(*ztp), GFP_KERNEL);
	if (!ztp)
		return -ENOMEM;
	ztp->pdev = pdev;
	zte_touch_deinit_ztp_release = 0;
	tpd_cdev = (long)ztp;
	platform_set_drvdata(pdev, ztp);
	zte_touch_pdev_register();

	ztp_read_touch_properties(ztp, pdev->dev.of_node);
	mutex_init(&ztp->cmd_mutex);
	mutex_init(&ztp->report_mutex);
	mutex_init(&ztp->tp_resume_mutex);
	ztp_create_proc_entries();

	if (ztp->touch_pdev) {
		ztp->fw_kobj = kobject_create_and_add("fwupdate", &ztp->touch_pdev->dev.kobj);
		if (ztp->fw_kobj && sysfs_create_bin_file(ztp->fw_kobj, &fwimage_attr)) {
			kobject_put(ztp->fw_kobj);
			ztp->fw_kobj = NULL;
		}
	}
	tpd_clean_all_event();
	ghost_check_reset();
	ufp_mac_init();
	if (tpd_workqueue_init()) {
		zte_touch_deinit();
		platform_set_drvdata(pdev, NULL);
		return -ENOMEM;
	}
	queue_delayed_work(ztp->control_queue, &ztp->probe_work, 375);
	tpd_zlog_init();
	queue_delayed_work(ztp->report_queue, &ztp->zlog_register_work, 1250);
	ztp->syna_probe_flag_001d = 0;
	ztp->probe_fail_chip_id = -1;
	ztp->ghost_reset_count = 0;
	init_completion(&ztp->ready);
	ztp->reserved_e00[1] = 0;
	return 0;
}
