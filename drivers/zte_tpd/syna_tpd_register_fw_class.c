// SPDX-License-Identifier: GPL-2.0-only
void syna_tpd_register_fw_class(struct syna_tcm *tcm)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	syna_charger_start(tcm);
	ztp->cb_init_tpinfo = tpd_init_tpinfo;
	ztp->cb_get_wakegesture = tpd_get_wakegesture;
	ztp->cb_enable_wakegesture = tpd_enable_wakegesture;
	ztp->cb_get_singlegamegesture = tpd_get_singlegamegesture;
	ztp->cb_set_singlegamegesture = tpd_set_singlegamegesture;
	ztp->cb_get_singleaodgesture = tpd_get_singleaodgesture;
	ztp->cb_set_singleaodgesture = tpd_set_singleaodgesture;
	ztp->cb_get_singlefpgesture = tpd_get_singlefpgesture;
	ztp->cb_set_singlefpgesture = tpd_set_singlefpgesture;
	ztp->cb_set_one_key = tpd_set_one_key;
	ztp->cb_get_one_key = tpd_get_one_key;
	ztp->cb_test_cmd_store = tpd_test_cmd_store;
	ztp->cb_test_cmd_show = tpd_test_cmd_show;
	ztp->cb_get_tp_report_rate = tpd_get_tp_report_rate;
	ztp->cb_set_tp_report_rate = tpd_set_tp_report_rate;
	ztp->cb_get_sensibility_level = tpd_get_sensibility_level;
	ztp->cb_set_sensibility_level = tpd_set_sensibility_level;
	ztp->cb_get_follow_hand_level = tpd_get_follow_hand_level;
	ztp->cb_set_follow_hand_level = tpd_set_follow_hand_level;
	ztp->cb_get_stability_level = tpd_get_stability_level;
	ztp->cb_set_stability_level = tpd_set_stability_level;
	ztp->cb_get_rotation_limit_level = tpd_get_rotation_limit_level;
	ztp->cb_set_rotation_limit_level = tpd_set_rotation_limit_level;
	ztp->cb_set_display_rotation = tpd_set_display_rotation;
	ztp->cb_get_play_game = tpd_get_play_game;
	ztp->cb_set_play_game = tpd_set_play_game;
	ztp->cb_set_game_partition = tpd_set_game_partition;
	ztp->cb_get_frame_data = tpd_get_frame_data;
	ztp->cb_set_frame_data = tpd_set_frame_data;
	ztp->cb_get_palm_mode = tpd_get_palm_mode;
	ztp->cb_set_palm_mode = tpd_set_palm_mode;
	ztp->cb_syna_ghost_check_reset = syna_ghost_check_reset;
	ztp->cb_set_fake_sleep = tpd_set_fake_sleep;
	ztp->cb_get_fake_sleep = tpd_get_fake_sleep;
	ztp->cb_set_screen_off_awake = tpd_set_screen_off_awake;
	ztp->cb_get_screen_off_awake = tpd_get_screen_off_awake;
	ztp->syna = tcm;
	ztp->max_x = tcm->max_x;
	ztp->max_y = tcm->max_y;
}
