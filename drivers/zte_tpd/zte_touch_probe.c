int zte_touch_probe(struct platform_device *pdev)
{
  struct ztp_device *ztp;
  int ret;
  __int64 v5; // x19
  struct device_node *v6;
  struct property *property; // x0
  struct property *v10; // x0
  struct property *v13; // x0
  char v16; // w8
  char v17; // w8
  char v18; // w8
  char v19; // w8
  char v20; // w8
  int v21; // w8
  int v22; // w8
  int v23; // w8
  int v24; // w0
  int v25; // w8
  struct property *v37; // x0
  struct proc_dir_entry *v40;
  u32 v129; // [xsp+4h] [xbp-Ch] BYREF

  if (!pdev)
    return -EINVAL;
  if (pdev->name && !strcmp(pdev->name, "zte_touch"))
    return 0;

  ztp = devm_kzalloc(&pdev->dev, sizeof(*ztp), GFP_KERNEL);
  if (ztp)
  {
    v5 = (__int64)ztp;
    ztp->pdev = pdev;
    zte_touch_deinit_ztp_release = 0;
    tpd_cdev = v5;
    platform_set_drvdata(pdev, ztp);
    ret = zte_touch_pdev_register();
    if (ret) {
      tpd_cdev = 0;
      platform_set_drvdata(pdev, NULL);
      return ret;
    }
    v6 = pdev->dev.of_node;
    v129 = 0;
    property = of_find_property(v6, "zte,tp_algo", 0);
    *(_BYTE *)(v5 + 27) = property != 0;
    v10 = of_find_property(v6, "zte,tp_long_press", 0);
    *(_BYTE *)(v5 + 37) = v10 != 0;
    if ( v10 )
    {
      if ( (of_property_read_variable_u32_array(v6, "zte,tp_long_press_timer", &v129, 1, 0) & 0x80000000) == 0 )
        *(_WORD *)(v5 + 60) = v129;
      if ( (of_property_read_variable_u32_array(v6, "zte,tp_long_press_left_v", &v129, 1, 0) & 0x80000000) == 0 )
        *(_BYTE *)(v5 + 52) = v129;
      if ( (of_property_read_variable_u32_array(v6, "zte,tp_long_press_right_v", &v129, 1, 0) & 0x80000000) == 0 )
        *(_BYTE *)(v5 + 53) = v129;
      if ( (of_property_read_variable_u32_array(v6, "zte,tp_long_press_left_h", &v129, 1, 0) & 0x80000000) == 0 )
        *(_BYTE *)(v5 + 54) = v129;
      if ( (of_property_read_variable_u32_array(v6, "zte,tp_long_press_right_h", &v129, 1, 0) & 0x80000000) == 0 )
        *(_BYTE *)(v5 + 55) = v129;
    }
    v13 = of_find_property(v6, "zte,ghost_check_config", 0);
    *(_BYTE *)(v5 + 1168) = v13 != 0;
    if ( v13 )
    {
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_single_time", &v129, 1, 0) < 0 )
        v16 = 25;
      else
        v16 = v129;
      *(_BYTE *)(v5 + 1169) = v16;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_multi_time", &v129, 1, 0) < 0 )
        v17 = 20;
      else
        v17 = v129;
      *(_BYTE *)(v5 + 1170) = v17;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_single_count", &v129, 1, 0) < 0 )
        v18 = 5;
      else
        v18 = v129;
      *(_BYTE *)(v5 + 1171) = v18;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_multi_count", &v129, 1, 0) < 0 )
        v19 = 8;
      else
        v19 = v129;
      *(_BYTE *)(v5 + 1172) = v19;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_start_time", &v129, 1, 0) < 0 )
        v20 = 35;
      else
        v20 = v129;
      *(_BYTE *)(v5 + 1173) = v20;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_ignore_id", &v129, 1, 0) < 0 )
        v21 = -1;
      else
        v21 = v129;
      *(_DWORD *)(v5 + 1176) = v21;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_ignore_edge_area", &v129, 1, 0) < 0 )
        v22 = 5121;
      else
        v22 = v129;
      *(_DWORD *)(v5 + 1180) = v22;
      if ( (int)of_property_read_variable_u32_array(v6, "zte,ghost_check_ignore_corner_x", &v129, 1, 0) < 0 )
        v23 = 801;
      else
        v23 = v129;
      *(_DWORD *)(v5 + 1184) = v23;
      v24 = of_property_read_variable_u32_array(v6, "zte,ghost_check_ignore_corner_y", &v129, 1, 0);
      v25 = v129;
      if ( v24 < 0 )
        v25 = 801;
    }
    else
    {
      *(_BYTE *)(v5 + 1173) = 35;
      *(_DWORD *)(v5 + 1169) = 134550553;
      *(_QWORD *)(v5 + 1176) = 0xC81FFFFFFFFLL;
      v25 = 801;
      *(_DWORD *)(v5 + 1184) = 801;
    }
    *(_DWORD *)(v5 + 1188) = v25;
    if ( (of_property_read_variable_u32_array(v6, "zte,tp_jitter_check", &v129, 1, 0) & 0x80000000) == 0 )
    {
      *(_BYTE *)(v5 + 36) = v129;
      if ( *(_BYTE *)(v5 + 36) )
      {
        if ( (of_property_read_variable_u32_array(v6, "zte,tp_jitter_timer", &v129, 1, 0) & 0x80000000) == 0 )
        {
          *(_WORD *)(v5 + 62) = v129;
        }
      }
    }
    if ( (of_property_read_variable_u32_array(v6, "zte,tp_edge_click_suppression_pixel", &v129, 1, 0) & 0x80000000) == 0 )
    {
      *(_BYTE *)(v5 + 38) = v129;
      *(_DWORD *)(v5 + 39) = 16843009 * *(unsigned __int8 *)(v5 + 38);
    }
    v37 = of_find_property(v6, "zte,ufp_enable", 0);
    *(_BYTE *)(v5 + 28) = v37 != 0;
    if ( v37 )
    {
      if ( (of_property_read_variable_u32_array(v6, "zte,ufp_circle_center_x", &v129, 1, 0) & 0x80000000) == 0 )
      {
        *(_WORD *)(v5 + 30) = v129;
      }
      if ( (of_property_read_variable_u32_array(v6, "zte,ufp_circle_center_y", &v129, 1, 0) & 0x80000000) == 0 )
      {
        *(_WORD *)(v5 + 32) = v129;
      }
      if ( (of_property_read_variable_u32_array(v6, "zte,ufp_circle_radius", &v129, 1, 0) & 0x80000000) == 0 )
      {
        *(_WORD *)(v5 + 34) = v129;
      }
    }
    mutex_init(&ztp->cmd_mutex);
    mutex_init(&ztp->report_mutex);
    mutex_init(&ztp->tp_resume_mutex);
    v40 = proc_mkdir("touchscreen", 0);
    tpd_proc_dir = v40;
    if ( v40 )
    {
      if ( !proc_create("ts_information", 436, v40, &proc_ops_tp_module_Info) )
        pr_warn("tpd: cannot create proc entry ts_information\n");
      if ( !proc_create("wake_gesture", 436, tpd_proc_dir, &proc_ops_wake_gesture) )
        pr_warn("tpd: cannot create proc entry wake_gesture\n");
      if ( !proc_create("smart_cover", 436, tpd_proc_dir, &proc_ops_smart_cover) )
        pr_warn("tpd: cannot create proc entry smart_cover\n");
      if ( !proc_create("glove_mode", 436, tpd_proc_dir, &proc_ops_glove) )
        pr_warn("tpd: cannot create proc entry glove_mode\n");
      if ( !proc_create("FW_upgrade", 436, tpd_proc_dir, &proc_ops_tpfwupgrade) )
        pr_warn("tpd: cannot create proc entry FW_upgrade\n");
      if ( !proc_create("suspend", 436, tpd_proc_dir, &proc_ops_suspend) )
        pr_warn("tpd: cannot create proc entry suspend\n");
      if ( !proc_create("headset_state", 436, tpd_proc_dir, &proc_ops_headset_state) )
        pr_warn("tpd: cannot create proc entry headset_state\n");
      if ( !proc_create("rotation_limit_level", 436, tpd_proc_dir, &proc_ops_rotation_limit_level) )
        pr_warn("tpd: cannot create proc entry rotation_limit_level\n");
      if ( !proc_create("mRotation", 436, tpd_proc_dir, &proc_ops_mrotation) )
        pr_warn("tpd: cannot create proc entry mRotation\n");
      if ( !proc_create("single_tap", 436, tpd_proc_dir, &proc_ops_single_tap) )
        pr_warn("tpd: cannot create proc entry single_tap\n");
      if ( !proc_create("single_aod", 436, tpd_proc_dir, &proc_ops_single_aod) )
        pr_warn("tpd: cannot create proc entry single_aod\n");
      if ( !proc_create("single_game", 436, tpd_proc_dir, &proc_ops_single_game) )
        pr_warn("tpd: cannot create proc entry single_game\n");
      if ( !proc_create("get_noise", 436, tpd_proc_dir, &proc_ops_get_noise) )
        pr_warn("tpd: cannot create proc entry get_noise\n");
      if ( !proc_create("edge_report_limit", 436, tpd_proc_dir, &proc_ops_edge_report_limit) )
        pr_warn("tpd: cannot create proc entry edge_report_limit\n");
      if ( !proc_create("one_key", 436, tpd_proc_dir, &proc_ops_onekey) )
        pr_warn("tpd: cannot create proc entry one_key\n");
      if ( !proc_create("play_game", 436, tpd_proc_dir, &proc_ops_playgame) )
        pr_warn("tpd: cannot create proc entry play_game\n");
      if ( !proc_create("tp_report_rate", 436, tpd_proc_dir, &proc_ops_tp_report_rate) )
        pr_warn("tpd: cannot create proc entry tp_report_rate\n");
      if ( !proc_create("follow_hand_level", 436, tpd_proc_dir, &proc_ops_follow_hand_level) )
        pr_warn("tpd: cannot create proc entry follow_hand_level\n");
      if ( !proc_create("stability_level", 436, tpd_proc_dir, &proc_ops_stability_level) )
        pr_warn("tpd: cannot create proc entry stability_level\n");
      if ( !proc_create("sensibility", 436, tpd_proc_dir, &proc_ops_sensibility_level) )
        pr_warn("tpd: cannot create proc entry sensibility\n");
      if ( !proc_create("game_partition", 436, tpd_proc_dir, &proc_ops_game_partition) )
        pr_warn("tpd: cannot create proc entry game_partition\n");
      if ( !proc_create("pen_only", 436, tpd_proc_dir, &proc_ops_pen_only) )
        pr_warn("tpd: cannot create proc entry pen_only\n");
      if ( !proc_create("finger_lock_flag", 436, tpd_proc_dir, &proc_ops_finger_lock_flag) )
        pr_warn("tpd: cannot create proc entry finger_lock_flag\n");
      if ( !proc_create("tp_self_test", 436, tpd_proc_dir, &proc_ops_tp_self_test) )
        pr_warn("tpd: cannot create proc entry tp_self_test\n");
      if ( !proc_create("tp_palm_mode", 436, tpd_proc_dir, &proc_ops_palm_mode) )
        pr_warn("tpd: cannot create proc entry tp_palm_mode\n");
      if ( !proc_create("fold_state", 436, tpd_proc_dir, &proc_ops_fold_state) )
        pr_warn("tpd: cannot create proc entry fold_state\n");
      if ( !proc_create("fake_sleep", 436, tpd_proc_dir, &proc_ops_fake_sleep) )
        pr_warn("tpd: cannot create proc entry fake_sleep\n");
      if ( !proc_create("screen_off_awake", 436, tpd_proc_dir, &proc_ops_screen_off_awake) )
        pr_warn("tpd: cannot create proc entry screen_off_awake\n");
      if ( !proc_create("zlog_debug", 436, tpd_proc_dir, &proc_ops_zlog_debug) )
        pr_warn("tpd: cannot create proc entry zlog_debug\n");
      if ( !proc_create("ghost_debug", 436, tpd_proc_dir, &proc_ops_ghost_debug) )
        pr_warn("tpd: cannot create proc entry ghost_debug\n");
      if ( !proc_create("BBAT_test", 436, tpd_proc_dir, &proc_ops_BBAT_test) )
        pr_warn("tpd: cannot create proc entry BBAT_test\n");
      if ( !proc_create("tp_test", 436, tpd_proc_dir, &proc_ops_tp_test) )
        pr_warn("tpd: cannot create proc entry tp_test\n");
      if ( !proc_create("frame_data", 436, tpd_proc_dir, &proc_ops_frame_data) )
        pr_warn("tpd: cannot create proc entry frame_data\n");
    }
    else
    {
      pr_warn("tpd: cannot create touchscreen proc directory\n");
    }
    if (ztp->touch_pdev) {
      ztp->fw_kobj = kobject_create_and_add("fwupdate", &ztp->touch_pdev->dev.kobj);
      if (ztp->fw_kobj && sysfs_create_bin_file(ztp->fw_kobj, &fwimage_attr)) {
        kobject_put(ztp->fw_kobj);
        ztp->fw_kobj = NULL;
      }
    }
    tpd_clean_all_event();
    ghost_check_reset();
    if (ufp_mac_init() || tpd_workqueue_init()) {
      zte_touch_deinit();
      platform_set_drvdata(pdev, NULL);
      return -ENOMEM;
    }
    *(_BYTE *)(v5 + 29) = 0;
    ztp->probe_fail_chip_id = -1;
    *(_DWORD *)(v5 + 1192) = 0;
    init_completion(&ztp->ready);
    *(_BYTE *)(v5 + 3585) = 0;
    tpd_zlog_init();
    queue_delayed_work(ztp->control_queue, &ztp->probe_work, 375);
    queue_delayed_work(ztp->report_queue, &ztp->zlog_register_work, 1250);
    return 0;
  }
  return -ENOMEM;
}
