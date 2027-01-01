/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _ZTE_TPD_ZLOG_H
#define _ZTE_TPD_ZLOG_H

#define ZTE_TPD_ZLOG_BUFFER_SIZE 2048

typedef enum zlog_error_no {
	TP_I2C_R_ERROR_NO = 1,
	TP_I2C_W_ERROR_NO,
	TP_I2C_R_WARN_NO,
	TP_I2C_W_WARN_NO,
	TP_SPI_R_ERROR_NO,
	TP_SPI_W_ERROR_NO,
	TP_SPI_R_WARN_NO,
	TP_SPI_W_WARN_NO,
	TP_CRC_ERROR_NO,
	TP_FW_UPGRADE_ERROR_NO,
	TP_ESD_CHECK_ERROR_NO,
	TP_ESD_CHECK_WARN_NO,
	TP_PROBE_ERROR_NO,
	TP_SUSPEND_GESTURE_OPEN_NO,
	TP_REQUEST_FIRMWARE_ERROR_NO,
	TP_GHOST_ERROR_NO,
	TP_HAL_SERVICE_CRASH_NO,
	TP_SAVE_BUFFER_FULL_NO,
	TP_ZLOG_ERROR_MAX,
} zlog_error_no;

enum zte_tpd_zlog_notify_code {
	ZLOG_TP_I2C_R_ERROR_NO = 1,
	ZLOG_TP_I2C_W_ERROR_NO = 2,
	ZLOG_TP_CRC_ERROR_NO = 3,
	ZLOG_TP_FW_UPGRADE_ERROR_NO = 4,
	ZLOG_TP_ESD_CHECK_ERROR_NO = 5,
	ZLOG_TP_SPI_R_ERROR_NO = 6,
	ZLOG_TP_SPI_W_ERROR_NO = 7,
	ZLOG_TP_SUSPEND_GESTURE_OPEN_NO = 9,
	ZLOG_TP_GHOST_ERROR_NO = 0x10,
	ZLOG_TP_HAL_SERVICE_CRASH_NO = 0x11,
	ZLOG_TP_SAVE_BUFFER_FULL_NO = 0x12,
	ZLOG_TP_I2C_R_WARN_NO = 0x40000b,
	ZLOG_TP_I2C_W_WARN_NO = 0x40000c,
	ZLOG_TP_SPI_R_WARN_NO = 0x40000d,
	ZLOG_TP_SPI_W_WARN_NO = 0x40000e,
	ZLOG_TP_ESD_CHECK_WARN_NO = 0x40000f,
};

struct zlog_client;

struct zlog_mod_info {
	u32 module_no;
	u32 reserved_04;
	const char *name;
	const char *module_name;
	const char *ic_name;
	const char *device_name;
	const struct file_operations *fops;
};

struct zlog_error_item {
	unsigned long count[TP_ZLOG_ERROR_MAX];
	unsigned long timer[TP_ZLOG_ERROR_MAX];
};

/* Partial overlay: only fields proven by the NX809J stock ELF/Ghidra are named. */
struct ztp_device {
	u32 wake_gesture_value;
	u32 smart_cover_value;
	u32 glove_value;
	u32 rotation_limit_value;
	u32 touch_rotation;
	u8 reserved_0014;
	u8 suspend_value;
	u8 suspend_request_value;
	u8 headset_value;
	u8 ignore_tp_irq;
	u8 reserved_0019[2];
	union { u8 one_key_enabled; u8 algo_open; };
	union { u8 reserved_001c; u8 ufp_enabled; };
	u8 syna_probe_flag_001d;
	union {
		u8 reserved_001e[0x24 - 0x1e];
		struct { u16 ufp_center_x, ufp_center_y, ufp_radius; };
	};
	u8 edge_jitter;
	u8 edge_enabled;
	union { u8 reserved_0026; u8 click_pixel; };
	u8 limit_left;
	u8 limit_right;
	u8 limit_top;
	u8 limit_bottom;
	u8 reserved_002b;
	u16 limit_inset;
	u16 limit_y_start;
	u8 reserved_0030[4];
	union {
		struct {
			u8 limit_landscape_left;
			u8 limit_landscape_right;
			u8 limit_landscape_top;
			u8 limit_landscape_bottom;
		};
		u8 long_press_pixels[4];
	};
	u8 limit_inset_enabled;
	u8 reserved_0039[3];
	u16 edge_replay_ms;
	union { u8 reserved_003e[2]; u16 jitter_timer; };
	u8 sensibility_value;
	char game_partition[0x441 - 0x41];
	u8 pen_only_value;
	u16 max_x;
	u16 max_y;
	u8 syna_probe_flag_0446;
	u8 reserved_0447;
	u32 fw_data_position;
	u32 single_fp_value;
	u32 single_aod_value;
	u32 single_game_value;
	u32 one_key_value;
	u32 play_game_value;
	u32 frame_data_value;
	u32 report_rate_value;
	u32 follow_hand_value;
	u32 stability_value;
	u32 reserved_0470;
	u32 finger_lock_value;
	u32 palm_mode_value;
	u32 fold_state_value;
	u32 fake_sleep_value;
	u32 screen_off_awake_value;
	u8 ghost_work_pending;
	u8 reserved_0489[3];
	u32 active_touch_count;
	union { u8 reserved_0490; u8 ghost_enabled; };
	u8 ghost_single_time;
	u8 ghost_multi_time;
	u8 ghost_single_count;
	u8 ghost_multi_count;
	u8 ghost_start_time;
	u8 reserved_0496[2];
	u32 ghost_ignore_id;
	s32 ghost_margin;
	s32 ghost_inner;
	s32 ghost_outer;
	s32 ghost_reset_count;
	u8 reserved_04ac[0x4b0 - 0x4ac];
	struct workqueue_struct *control_queue;
	struct workqueue_struct *report_queue;
	struct delayed_work edge_release[10];
	struct delayed_work probe_work;
	struct delayed_work ghost_work;
	struct work_struct suspend_work;
	struct work_struct resume_work;
	struct delayed_work lcd_work;
	struct zlog_client *zlog_client;
	struct delayed_work zlog_register_work;
	struct zlog_error_item zlog_item;
	char *ztp_zlog_buffer;
	bool zlog_registered;
	u8 reserved_bf1[7];
	unsigned long tp_reset_timer;
	s8 probe_fail_chip_id;
	u8 reserved_c01[0xc50 - 0xc01];
	struct kobject *fw_kobj;
	struct tpd_firmware_data *fw_data;
	struct mutex cmd_mutex;
	struct mutex report_mutex;
	struct mutex tp_resume_mutex;
	u32 ic_type;
	u8 reserved_cf4[8];
	u32 module_id;
	u32 firmware_version;
	u32 config_version;
	u32 display_version;
	u32 i2c_address;
	u8 reserved_d10[4];
	u32 spi_number;
	char chip_name[0x28];
	char module_name[0x28];
	char chip_hw_version[0x28];
	char fw_update_status[0x28];
	struct syna_tcm *syna;
	u8 reserved_dc0[8];
	struct platform_device *pdev;
	struct platform_device *touch_pdev;
	struct syna_tcm *pm_context;
	struct completion ready;
	u8 reserved_e00[8];
	typeof(&tpd_goodix_ts_resume) resume_cb;
	typeof(&tpd_goodix_ts_suspend) suspend_cb;
	int (*fw_upgrade)(struct ztp_device *cdev, char *data, int size);
	typeof(&tpd_init_tpinfo) cb_init_tpinfo;
	typeof(&tpd_get_wakegesture) cb_get_wakegesture;
	typeof(&tpd_enable_wakegesture) cb_enable_wakegesture;
	typeof(&tpd_get_palm_mode) slot_smart_cover_read;
	typeof(&tpd_set_palm_mode) slot_smart_cover_write;
	typeof(&tpd_get_palm_mode) slot_glove_read;
	typeof(&tpd_set_palm_mode) slot_glove_write;
	typeof(&tpd_get_palm_mode) slot_suspend_read;
	unsigned long slot_suspend_write;
	unsigned long slot_need_awake;
	typeof(&tpd_set_palm_mode) slot_headset_write;
	typeof(&tpd_get_palm_mode) slot_headset_read;
	typeof(&tpd_set_rotation_limit_level) cb_set_rotation_limit_level;
	typeof(&tpd_get_rotation_limit_level) cb_get_rotation_limit_level;
	typeof(&tpd_set_display_rotation) cb_set_display_rotation;
	u8 reserved_e98[24];
	typeof(&tpd_reset_gpio_output) slot_reset_gpio;
	typeof(&tpd_get_singlefpgesture) cb_get_singlefpgesture;
	typeof(&tpd_set_singlefpgesture) cb_set_singlefpgesture;
	typeof(&tpd_get_singleaodgesture) cb_get_singleaodgesture;
	typeof(&tpd_set_singleaodgesture) cb_set_singleaodgesture;
	typeof(&tpd_get_singlegamegesture) cb_get_singlegamegesture;
	typeof(&tpd_set_singlegamegesture) cb_set_singlegamegesture;
	typeof(&tpd_get_palm_mode) slot_noise_read;
	typeof(&tpd_get_one_key) cb_get_one_key;
	typeof(&tpd_set_one_key) cb_set_one_key;
	typeof(&tpd_get_play_game) cb_get_play_game;
	typeof(&tpd_set_play_game) cb_set_play_game;
	typeof(&tpd_set_tp_report_rate) cb_set_tp_report_rate;
	typeof(&tpd_get_tp_report_rate) cb_get_tp_report_rate;
	typeof(&tpd_set_follow_hand_level) cb_set_follow_hand_level;
	typeof(&tpd_get_follow_hand_level) cb_get_follow_hand_level;
	typeof(&tpd_set_stability_level) cb_set_stability_level;
	typeof(&tpd_get_stability_level) cb_get_stability_level;
	u8 reserved_f40[16];
	typeof(&tpd_set_game_partition) cb_set_game_partition;
	typeof(&tpd_set_sensibility_level) slot_gpio_mode;
	typeof(&tpd_get_sensibility_level) cb_get_sensibility_level;
	typeof(&tpd_set_sensibility_level) cb_set_sensibility_level;
	u8 reserved_f70[16];
	typeof(&tpd_get_palm_mode) slot_pen_only_read;
	typeof(&tpd_set_sensibility_level) slot_pen_only_write;
	typeof(&tpd_get_palm_mode) shutdown_cb;
	typeof(&tpd_test_cmd_show) cb_test_cmd_show;
	typeof(&tpd_test_cmd_store) cb_test_cmd_store;
	typeof(&tpd_get_palm_mode) cb_get_palm_mode;
	typeof(&tpd_set_palm_mode) cb_set_palm_mode;
	typeof(&tpd_get_palm_mode) slot_fold_state_read;
	typeof(&tpd_set_palm_mode) slot_fold_state_write;
	typeof(&tpd_get_fake_sleep) cb_get_fake_sleep;
	typeof(&tpd_set_fake_sleep) cb_set_fake_sleep;
	typeof(&tpd_get_screen_off_awake) cb_get_screen_off_awake;
	typeof(&tpd_set_screen_off_awake) cb_set_screen_off_awake;
	typeof(&tpd_get_palm_mode) slot_bbat_read;
	typeof(&syna_ghost_check_reset) cb_syna_ghost_check_reset;
	typeof(&tpd_set_frame_data) cb_set_frame_data;
	typeof(&tpd_get_frame_data) cb_get_frame_data;
};

static_assert(sizeof(struct zlog_mod_info) == 48);
static_assert(sizeof(struct delayed_work) == 0x68);
static_assert(offsetof(struct ztp_device, wake_gesture_value) == 0x0);
static_assert(offsetof(struct ztp_device, smart_cover_value) == 0x4);
static_assert(offsetof(struct ztp_device, glove_value) == 0x8);
static_assert(offsetof(struct ztp_device, suspend_value) == 0x15);
static_assert(offsetof(struct ztp_device, suspend_request_value) == 0x16);
static_assert(offsetof(struct ztp_device, headset_value) == 0x17);
static_assert(offsetof(struct ztp_device, pen_only_value) == 0x441);
static_assert(offsetof(struct ztp_device, fold_state_value) == 0x47c);
static_assert(offsetof(struct ztp_device, rotation_limit_value) == 0xc);
static_assert(offsetof(struct ztp_device, sensibility_value) == 0x40);
static_assert(offsetof(struct ztp_device, single_fp_value) == 0x44c);
static_assert(offsetof(struct ztp_device, single_aod_value) == 0x450);
static_assert(offsetof(struct ztp_device, single_game_value) == 0x454);
static_assert(offsetof(struct ztp_device, one_key_value) == 0x458);
static_assert(offsetof(struct ztp_device, play_game_value) == 0x45c);
static_assert(offsetof(struct ztp_device, frame_data_value) == 0x460);
static_assert(offsetof(struct ztp_device, report_rate_value) == 0x464);
static_assert(offsetof(struct ztp_device, follow_hand_value) == 0x468);
static_assert(offsetof(struct ztp_device, stability_value) == 0x46c);
static_assert(offsetof(struct ztp_device, palm_mode_value) == 0x478);
static_assert(offsetof(struct ztp_device, fake_sleep_value) == 0x480);
static_assert(offsetof(struct ztp_device, screen_off_awake_value) == 0x484);
static_assert(offsetof(struct ztp_device, touch_rotation) == 0x10);
static_assert(offsetof(struct ztp_device, edge_jitter) == 0x24);
static_assert(offsetof(struct ztp_device, edge_replay_ms) == 0x3c);
static_assert(offsetof(struct ztp_device, ghost_work_pending) == 0x488);
static_assert(offsetof(struct ztp_device, active_touch_count) == 0x48c);
static_assert(offsetof(struct ztp_device, ghost_start_time) == 0x495);
static_assert(offsetof(struct ztp_device, ghost_ignore_id) == 0x498);
static_assert(offsetof(struct ztp_device, ghost_reset_count) == 0x4a8);
static_assert(offsetof(struct ztp_device, limit_left) == 0x27);
static_assert(offsetof(struct ztp_device, limit_inset) == 0x2c);
static_assert(offsetof(struct ztp_device, limit_y_start) == 0x2e);
static_assert(offsetof(struct ztp_device, limit_landscape_left) == 0x34);
static_assert(offsetof(struct ztp_device, limit_inset_enabled) == 0x38);
static_assert(offsetof(struct ztp_device, one_key_enabled) == 0x1b);
static_assert(offsetof(struct ztp_device, max_x) == 0x442);
static_assert(offsetof(struct ztp_device, max_y) == 0x444);
static_assert(offsetof(struct ztp_device, ghost_margin) == 0x49c);
static_assert(offsetof(struct ztp_device, ghost_inner) == 0x4a0);
static_assert(offsetof(struct ztp_device, ghost_outer) == 0x4a4);
static_assert(offsetof(struct ztp_device, fw_data_position) == 0x448);
static_assert(offsetof(struct ztp_device, control_queue) == 0x4b0);
static_assert(offsetof(struct ztp_device, report_queue) == 0x4b8);
static_assert(offsetof(struct ztp_device, edge_release) == 0x4c0);
static_assert(offsetof(struct ztp_device, probe_work) == 0x8d0);
static_assert(offsetof(struct ztp_device, ghost_work) == 0x938);
static_assert(offsetof(struct ztp_device, suspend_work) == 0x9a0);
static_assert(offsetof(struct ztp_device, resume_work) == 0x9c0);
static_assert(offsetof(struct ztp_device, lcd_work) == 0x9e0);
static_assert(offsetof(struct ztp_device, ready) == 0xde0);
static_assert(offsetof(struct ztp_device, zlog_client) == 0xa48);
static_assert(offsetof(struct ztp_device, zlog_register_work) == 0xa50);
static_assert(offsetof(struct ztp_device, zlog_item) == 0xab8);
static_assert(offsetof(struct ztp_device, ztp_zlog_buffer) == 0xbe8);
static_assert(offsetof(struct ztp_device, zlog_registered) == 0xbf0);
static_assert(offsetof(struct ztp_device, tp_reset_timer) == 0xbf8);
static_assert(offsetof(struct ztp_device, probe_fail_chip_id) == 0xc00);
static_assert(offsetof(struct ztp_device, firmware_version) == 0xd00);
static_assert(offsetof(struct ztp_device, fw_kobj) == 0xc50);
static_assert(offsetof(struct ztp_device, cmd_mutex) == 0xc60);
static_assert(offsetof(struct ztp_device, report_mutex) == 0xc90);
static_assert(offsetof(struct ztp_device, tp_resume_mutex) == 0xcc0);
static_assert(offsetof(struct ztp_device, ic_type) == 0xcf0);
static_assert(offsetof(struct ztp_device, algo_open) == 0x1b);
static_assert(offsetof(struct ztp_device, click_pixel) == 0x26);
static_assert(offsetof(struct ztp_device, long_press_pixels) == 0x34);
static_assert(offsetof(struct ztp_device, jitter_timer) == 0x3e);
static_assert(offsetof(struct ztp_device, game_partition) == 0x41);
static_assert(offsetof(struct ztp_device, module_id) == 0xcfc);
static_assert(offsetof(struct ztp_device, config_version) == 0xd04);
static_assert(offsetof(struct ztp_device, display_version) == 0xd08);
static_assert(offsetof(struct ztp_device, i2c_address) == 0xd0c);
static_assert(offsetof(struct ztp_device, spi_number) == 0xd14);
static_assert(offsetof(struct ztp_device, chip_name) == 0xd18);
static_assert(offsetof(struct ztp_device, module_name) == 0xd40);
static_assert(offsetof(struct ztp_device, chip_hw_version) == 0xd68);
static_assert(offsetof(struct ztp_device, fw_update_status) == 0xd90);
static_assert(offsetof(struct ztp_device, syna) == 0xdb8);
static_assert(offsetof(struct ztp_device, pdev) == 0xdc8);
static_assert(offsetof(struct ztp_device, touch_pdev) == 0xdd0);
static_assert(offsetof(struct ztp_device, pm_context) == 0xdd8);
static_assert(offsetof(struct ztp_device, resume_cb) == 0xe08);
static_assert(offsetof(struct ztp_device, suspend_cb) == 0xe10);
static_assert(offsetof(struct ztp_device, fw_upgrade) == 0xe18);
static_assert(offsetof(struct ztp_device, cb_init_tpinfo) == 0xe20);
static_assert(offsetof(struct ztp_device, cb_get_wakegesture) == 0xe28);
static_assert(offsetof(struct ztp_device, cb_enable_wakegesture) == 0xe30);
static_assert(offsetof(struct ztp_device, slot_smart_cover_read) == 0xe38);
static_assert(offsetof(struct ztp_device, slot_smart_cover_write) == 0xe40);
static_assert(offsetof(struct ztp_device, slot_glove_read) == 0xe48);
static_assert(offsetof(struct ztp_device, slot_glove_write) == 0xe50);
static_assert(offsetof(struct ztp_device, slot_suspend_read) == 0xe58);
static_assert(offsetof(struct ztp_device, slot_suspend_write) == 0xe60);
static_assert(offsetof(struct ztp_device, slot_need_awake) == 0xe68);
static_assert(offsetof(struct ztp_device, slot_headset_write) == 0xe70);
static_assert(offsetof(struct ztp_device, slot_headset_read) == 0xe78);
static_assert(offsetof(struct ztp_device, cb_set_rotation_limit_level) == 0xe80);
static_assert(offsetof(struct ztp_device, cb_get_rotation_limit_level) == 0xe88);
static_assert(offsetof(struct ztp_device, cb_set_display_rotation) == 0xe90);
static_assert(offsetof(struct ztp_device, ignore_tp_irq) == 0x18);
static_assert(offsetof(struct ztp_device, slot_reset_gpio) == 0xeb0);
static_assert(offsetof(struct ztp_device, slot_gpio_mode) == 0xf58);
static_assert(offsetof(struct ztp_device, shutdown_cb) == 0xf90);
static_assert(offsetof(struct ztp_device, cb_get_singlefpgesture) == 0xeb8);
static_assert(offsetof(struct ztp_device, cb_set_singlefpgesture) == 0xec0);
static_assert(offsetof(struct ztp_device, cb_get_singleaodgesture) == 0xec8);
static_assert(offsetof(struct ztp_device, cb_set_singleaodgesture) == 0xed0);
static_assert(offsetof(struct ztp_device, cb_get_singlegamegesture) == 0xed8);
static_assert(offsetof(struct ztp_device, cb_set_singlegamegesture) == 0xee0);
static_assert(offsetof(struct ztp_device, cb_get_one_key) == 0xef0);
static_assert(offsetof(struct ztp_device, cb_set_one_key) == 0xef8);
static_assert(offsetof(struct ztp_device, cb_get_play_game) == 0xf00);
static_assert(offsetof(struct ztp_device, cb_set_play_game) == 0xf08);
static_assert(offsetof(struct ztp_device, cb_set_tp_report_rate) == 0xf10);
static_assert(offsetof(struct ztp_device, cb_get_tp_report_rate) == 0xf18);
static_assert(offsetof(struct ztp_device, cb_set_follow_hand_level) == 0xf20);
static_assert(offsetof(struct ztp_device, cb_get_follow_hand_level) == 0xf28);
static_assert(offsetof(struct ztp_device, cb_set_stability_level) == 0xf30);
static_assert(offsetof(struct ztp_device, cb_get_stability_level) == 0xf38);
static_assert(offsetof(struct ztp_device, cb_set_game_partition) == 0xf50);
static_assert(offsetof(struct ztp_device, cb_get_sensibility_level) == 0xf60);
static_assert(offsetof(struct ztp_device, cb_set_sensibility_level) == 0xf68);
static_assert(offsetof(struct ztp_device, slot_pen_only_read) == 0xf80);
static_assert(offsetof(struct ztp_device, slot_pen_only_write) == 0xf88);
static_assert(offsetof(struct ztp_device, cb_test_cmd_show) == 0xf98);
static_assert(offsetof(struct ztp_device, cb_test_cmd_store) == 0xfa0);
static_assert(offsetof(struct ztp_device, cb_get_palm_mode) == 0xfa8);
static_assert(offsetof(struct ztp_device, cb_set_palm_mode) == 0xfb0);
static_assert(offsetof(struct ztp_device, slot_fold_state_read) == 0xfb8);
static_assert(offsetof(struct ztp_device, slot_fold_state_write) == 0xfc0);
static_assert(offsetof(struct ztp_device, cb_get_fake_sleep) == 0xfc8);
static_assert(offsetof(struct ztp_device, cb_set_fake_sleep) == 0xfd0);
static_assert(offsetof(struct ztp_device, cb_get_screen_off_awake) == 0xfd8);
static_assert(offsetof(struct ztp_device, cb_set_screen_off_awake) == 0xfe0);
static_assert(offsetof(struct ztp_device, slot_bbat_read) == 0xfe8);
static_assert(offsetof(struct ztp_device, cb_syna_ghost_check_reset) == 0xff0);
static_assert(offsetof(struct ztp_device, cb_set_frame_data) == 0xff8);
static_assert(offsetof(struct ztp_device, cb_get_frame_data) == 0x1000);
static_assert(offsetof(struct ztp_device, finger_lock_value) == 0x474);
static_assert(offsetof(struct ztp_device, slot_noise_read) == 0xee8);
static_assert(offsetof(struct ztp_device, fw_data) == 0xc58);
static_assert(sizeof(struct ztp_device) == 0x1008);

#define ZTP_OFFSET(member) offsetof(struct ztp_device, member)

extern struct zlog_mod_info zlog_tp_dev;
extern struct zlog_client *zlog_register_client(struct zlog_mod_info *module);
extern void zlog_client_record(struct zlog_client *client, const char *format, ...);
extern void zlog_client_notify(struct zlog_client *client, u32 event);

static inline struct ztp_device *tpd_zlog_device(void)
{
	return (struct ztp_device *)(unsigned long)tpd_cdev;
}

void tpd_zlog_register(struct ztp_device *cdev);
int tpd_zlog_check(zlog_error_no error_no);
void tpd_zlog_record_notify(zlog_error_no error_no);
void zlog_register_work(struct work_struct *work);
void zlog_register_work_init(void);
void zlog_register_work_deinit(void);
void tpd_zlog_init(void);
ssize_t tp_zlog_debug_read(struct file *file, char __user *buffer,
			   size_t count, loff_t *offset);
ssize_t tp_zlog_debug_write(struct file *file, const char __user *buffer,
			    size_t len, loff_t *offset);

#endif
