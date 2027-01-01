/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _ZTE_TPD_SYNA_LAYOUT_H
#define _ZTE_TPD_SYNA_LAYOUT_H

#include <linux/build_bug.h>
#include <linux/completion.h>
#include <linux/mutex.h>
#include <linux/miscdevice.h>
#include <linux/notifier.h>
#include <linux/platform_device.h>
#include <linux/stddef.h>
#include <linux/types.h>
#include <linux/wait.h>
#include <linux/workqueue.h>

struct tcm_dev;
struct spi_device;
struct regulator;
struct syna_hw_interface;

/*
 * TouchComm's transport-facing interface is embedded at offset 0x08 in the
 * platform object. Its nominal tag is part of the stock KCFI contract.
 */
struct tcm_hw_platform {
	struct syna_hw_interface *owner;
	u8 bus_type;
	u8 reserved_0009[0x03];
	u32 rd_chunk_size;
	u32 wr_chunk_size;
	u8 reserved_0014[0x0c];
	int (*read)(struct tcm_hw_platform *platform, u8 *data, u32 length);
	int (*write)(struct tcm_hw_platform *platform, u8 *data, u32 length);
	void *wait_irq;
	int (*enable_irq)(struct tcm_hw_platform *platform, bool enable);
};

struct syna_hw_attn_data {
	int irq_gpio;
	int irq_on_state;
	unsigned long irq_flags;
	int irq_id;
	u8 irq_enabled;
	u8 reserved_0015[0x03];
	struct mutex irq_en_mutex;
};

/*
 * Partial hardware interface overlay. Every named member is tied to an
 * access in the NX809J stock ELF; unresolved regions remain explicit bytes.
 */
struct syna_hw_interface {
	struct spi_device *spi;
	struct tcm_hw_platform tcm_platform;
	u8 reserved_0048[0x18];
	u32 spi_mode;
	u32 spi_byte_delay_us;
	u32 spi_block_delay_us;
	u32 reserved_006c;
	struct mutex bus_mutex;
	u8 reserved_after_bus[0xa0 - 0x70 - sizeof(struct mutex)];
	int io_switch_gpio;
	u32 io_switch_state;
	union {
		struct syna_hw_attn_data bdata_attn;
		struct {
			int irq_gpio;
			int irq_on_state;
			unsigned long irq_flags;
			int irq_id;
			u8 irq_enabled;
			u8 reserved_00bd[0x03];
			struct mutex irq_en_mutex;
		};
	};
	int reset_gpio;
	int reset_on_state;
	u32 reset_delay_ms;
	u32 reset_active_ms;
	u32 vdd_control;
	u32 reserved_0104;
	const char *vdd_name;
	struct regulator *vdd_reg;
	int vdd_gpio;
	u32 reserved_011c;
	u32 vdd_on_delay_ms;
	u32 vdd_off_delay_ms;
	u32 avdd_control;
	u32 reserved_012c;
	const char *avdd_name;
	struct regulator *avdd_reg;
	int avdd_gpio;
	u32 reserved_0144;
	u32 avdd_on_delay_ms;
	u32 avdd_off_delay_ms;
	u32 power_on_state;
	u32 power_delay_ms;
	u32 command_timeout_ms;
	u32 command_polling_ms;
	u32 command_turnaround_us[2];
	u32 command_retry_ms;
	u32 fw_switch_delay_ms;
	u32 flash_access_delay_us[3];
	u32 reserved_017c;
	int (*power_on)(struct syna_hw_interface *hw_if, bool on);
	void (*hw_reset)(struct syna_hw_interface *hw_if);
};

struct syna_event_data_buffer {
	void *data;
	u32 size;
	u32 length;
	struct mutex mutex;
	u8 reserved_after_mutex[0x30 - sizeof(struct mutex)];
	u8 lock_depth;
	u8 reserved_0041[0x07];
};

/* Per-object fields used by the TouchComm report parser and input dispatcher. */
struct syna_touch_object {
	u8 status;
	u8 reserved_01[3];
	u32 x;
	u32 y;
	u32 width_x;
	u32 width_y;
	u8 reserved_14[0x20];
};

static_assert(sizeof(struct syna_touch_object) == 0x34);
static_assert(offsetof(struct syna_touch_object, x) == 0x04);
static_assert(offsetof(struct syna_touch_object, width_y) == 0x10);

/*
 * Partial Synaptics application-device overlay. The object is allocated as
 * 0x6d0 bytes by the stock probe. Unverified fields remain opaque.
 */
struct syna_tcm {
	struct tcm_dev *tcm_dev;
	struct platform_device *pdev;
	u8 touch_header[0x08];
	struct syna_touch_object touch_objects[10];
	u32 report_gesture;
	u8 reserved_0224[0x40];
	u8 previous_touch_status[10];
	u8 reserved_026e[2];
	struct syna_hw_interface *hw_if;
	struct mutex input_mutex;
	u8 reserved_after_input_mutex[0x30 - sizeof(struct mutex)];
	struct syna_event_data_buffer event_data;
	pid_t isr_pid;
	u8 irq_wake_enabled;
	u8 reserved_02f5[0x384 - 0x2f5];
	s32 report_block_count;
	u8 reserved_0388[0x10];
	struct kobject *sysfs_dir;
	struct kobject *utility_dir;
	struct kobject *testing_dir;
	struct input_dev *input;
	u32 max_x;
	u32 max_y;
	u32 max_objects;
	u8 reserved_03c4[0x04];
	struct delayed_work reflash_work;
	struct workqueue_struct *reflash_queue;
	u32 report_frame_length;
	u8 reserved_043c[0x0c];
	wait_queue_head_t frame_wait;
	void *frame_storage;
	u32 frame_available;
	u8 reserved_046c[4];
	struct mutex frame_mutex;
	u8 reserved_after_frame_mutex[0x4a0 - 0x470 - sizeof(struct mutex)];
	struct miscdevice misc;
	u8 reserved_after_misc[0x520 - 0x4a0 - sizeof(struct miscdevice)];
	u32 helper_pending;
	u8 reserved_0524[0x04];
	struct work_struct helper_work;
	struct workqueue_struct *workqueue;
	void *panel_cookie;
	struct completion pm_resume_completion;
	u8 pm_resume_wait_enabled;
	u8 reserved_0579[0x03];
	union { u32 pm_resume_wait_bypass; u32 power_state; };
	u8 suspend_skip_sleep;
	u8 lowpwr_gesture_available;
	union { u8 reserved_0582; u8 connected; };
	u8 reflash_initialized;
	u8 report_block_override;
	u8 reserved_0585[0x03];
	struct completion reflash_ready;
	void *managed_buffer;
	u32 gesture_config_05b0;
	u32 gesture_config_05b4;
	u32 gesture_config_05b8;
	u32 gesture_config_05bc;
	u8 reserved_05c0[4];
	u32 gesture_config_05c4;
	u8 reserved_05c8[0x0c];
	u32 resume_gesture_mode_05d4;
	u8 reserved_05d8[0x04];
	u32 play_game_mode;
	union { u32 suspend_aux_05e0; u32 frame_capture_enabled; };
	u32 large_area_report_enabled;
	u32 resume_state_05e8;
	u32 resume_state_05ec;
	u32 resume_state_05f0;
	u32 resume_state_05f4;
	u32 default_report_rate;
	u32 touch_level_low;
	u32 touch_level_middle;
	u32 touch_level_high;
	u32 resume_rotation_0608;
	u32 display_rotation;
	u8 reserved_0610[8];
	u32 boot_mode;
	u32 reserved_061c;
	struct delayed_work charger_work;
	struct workqueue_struct *charger_queue;
	struct notifier_block charger_notifier;
	int (*connect)(struct syna_tcm *tcm);
	int (*disconnect)(struct syna_tcm *tcm);
	int (*set_up_app_fw)(struct syna_tcm *tcm);
	int (*resume)(struct device *dev);
	int (*suspend)(struct device *dev);
};

struct ufp_tp_ops_struct {
	union {
		struct {
			struct platform_device *pdev;
			union {
				int single_tap_pending;
				int field_8;
			};
			union {
				int field_0c;
				int field_c;
			};
			struct delayed_work single_tap_work;
			struct workqueue_struct *single_tap_queue;
		};
		struct {
			u8 reserved_0000[0x80];
			struct completion gesture_complete;
			union {
				struct {
					u8 field_a0;
					u8 field_a1;
				};
				u16 pending_flags;
			};
			u8 field_a2;
		};
		u8 opaque[0xa8];
	};
};

static_assert(offsetof(struct tcm_hw_platform, owner) == 0x00);
static_assert(offsetof(struct tcm_hw_platform, bus_type) == 0x08);
static_assert(offsetof(struct tcm_hw_platform, rd_chunk_size) == 0x0c);
static_assert(offsetof(struct tcm_hw_platform, wr_chunk_size) == 0x10);
static_assert(offsetof(struct tcm_hw_platform, read) == 0x20);
static_assert(offsetof(struct tcm_hw_platform, write) == 0x28);
static_assert(offsetof(struct tcm_hw_platform, wait_irq) == 0x30);
static_assert(offsetof(struct tcm_hw_platform, enable_irq) == 0x38);
static_assert(sizeof(struct tcm_hw_platform) == 0x40);

static_assert(offsetof(struct syna_hw_attn_data, irq_gpio) == 0x00);
static_assert(offsetof(struct syna_hw_attn_data, irq_on_state) == 0x04);
static_assert(offsetof(struct syna_hw_attn_data, irq_flags) == 0x08);
static_assert(offsetof(struct syna_hw_attn_data, irq_id) == 0x10);
static_assert(offsetof(struct syna_hw_attn_data, irq_enabled) == 0x14);
static_assert(offsetof(struct syna_hw_attn_data, irq_en_mutex) == 0x18);
static_assert(sizeof(struct syna_hw_attn_data) == 0x48);

static_assert(offsetof(struct syna_hw_interface, tcm_platform) == 0x08);
static_assert(offsetof(struct syna_hw_interface, tcm_platform.read) == 0x28);
static_assert(offsetof(struct syna_hw_interface, tcm_platform.write) == 0x30);
static_assert(offsetof(struct syna_hw_interface, tcm_platform.enable_irq) == 0x40);
static_assert(offsetof(struct syna_hw_interface, spi_mode) == 0x60);
static_assert(offsetof(struct syna_hw_interface, bus_mutex) == 0x70);
static_assert(offsetof(struct syna_hw_interface, io_switch_gpio) == 0xa0);
static_assert(offsetof(struct syna_hw_interface, vdd_control) == 0x100);
static_assert(offsetof(struct syna_hw_interface, vdd_name) == 0x108);
static_assert(offsetof(struct syna_hw_interface, avdd_control) == 0x128);
static_assert(offsetof(struct syna_hw_interface, avdd_name) == 0x130);
static_assert(offsetof(struct syna_hw_interface, power_on_state) == 0x150);
static_assert(offsetof(struct syna_hw_interface, flash_access_delay_us) == 0x170);
static_assert(offsetof(struct syna_hw_interface, irq_gpio) == 0xa8);
static_assert(offsetof(struct syna_hw_interface, irq_on_state) == 0xac);
static_assert(offsetof(struct syna_hw_interface, irq_flags) == 0xb0);
static_assert(offsetof(struct syna_hw_interface, irq_id) == 0xb8);
static_assert(offsetof(struct syna_hw_interface, irq_enabled) == 0xbc);
static_assert(offsetof(struct syna_hw_interface, irq_en_mutex) == 0xc0);
static_assert(offsetof(struct syna_hw_interface, reset_gpio) == 0xf0);
static_assert(offsetof(struct syna_hw_interface, reset_on_state) == 0xf4);
static_assert(offsetof(struct syna_hw_interface, reset_delay_ms) == 0xf8);
static_assert(offsetof(struct syna_hw_interface, reset_active_ms) == 0xfc);
static_assert(offsetof(struct syna_hw_interface, power_on) == 0x180);
static_assert(offsetof(struct syna_hw_interface, hw_reset) == 0x188);
static_assert(sizeof(struct syna_hw_interface) == 0x190);

static_assert(offsetof(struct syna_tcm, tcm_dev) == 0x00);
static_assert(offsetof(struct syna_tcm, pdev) == 0x08);
static_assert(offsetof(struct syna_tcm, touch_header) == 0x10);
static_assert(offsetof(struct syna_tcm, touch_objects) == 0x18);
static_assert(offsetof(struct syna_tcm, report_gesture) == 0x220);
static_assert(offsetof(struct syna_tcm, previous_touch_status) == 0x264);
static_assert(offsetof(struct syna_tcm, report_block_count) == 0x384);
static_assert(offsetof(struct syna_tcm, report_frame_length) == 0x438);
static_assert(offsetof(struct syna_tcm, report_block_override) == 0x584);
static_assert(offsetof(struct syna_tcm, large_area_report_enabled) == 0x5e4);
static_assert(offsetof(struct syna_tcm, hw_if) == 0x270);
static_assert(offsetof(struct syna_tcm, event_data) == 0x2a8);
static_assert(offsetof(struct syna_tcm, isr_pid) == 0x2f0);
static_assert(offsetof(struct syna_tcm, sysfs_dir) == 0x398);
static_assert(offsetof(struct syna_tcm, utility_dir) == 0x3a0);
static_assert(offsetof(struct syna_tcm, testing_dir) == 0x3a8);
static_assert(offsetof(struct syna_tcm, reflash_work) == 0x3c8);
static_assert(offsetof(struct syna_tcm, reflash_initialized) == 0x583);
static_assert(offsetof(struct syna_tcm, reflash_ready) == 0x588);
static_assert(offsetof(struct syna_tcm, play_game_mode) == 0x5dc);
static_assert(offsetof(struct syna_tcm, suspend_aux_05e0) == 0x5e0);
static_assert(offsetof(struct syna_tcm, default_report_rate) == 0x5f8);
static_assert(offsetof(struct syna_tcm, reflash_queue) == 0x430);
static_assert(offsetof(struct syna_tcm, helper_pending) == 0x520);
static_assert(offsetof(struct syna_tcm, helper_work) == 0x528);
static_assert(offsetof(struct syna_tcm, set_up_app_fw) == 0x6b8);
static_assert(offsetof(struct syna_tcm, input_mutex) == 0x278);
static_assert(offsetof(struct syna_tcm, max_objects) == 0x3c0);
static_assert(offsetof(struct syna_tcm, event_data.data) == 0x2a8);
static_assert(offsetof(struct syna_tcm, event_data.size) == 0x2b0);
static_assert(offsetof(struct syna_tcm, event_data.lock_depth) == 0x2e8);
static_assert(offsetof(struct syna_tcm, frame_storage) == 0x460);
static_assert(offsetof(struct syna_tcm, workqueue) == 0x548);
static_assert(offsetof(struct syna_tcm, panel_cookie) == 0x550);
static_assert(offsetof(struct syna_tcm, managed_buffer) == 0x5a8);
static_assert(offsetof(struct input_dev, name) == 0x00);
static_assert(offsetof(struct input_dev, phys) == 0x08);
static_assert(offsetof(struct input_dev, id) == 0x18);
static_assert(offsetof(struct input_dev, propbit) == 0x20);
static_assert(offsetof(struct input_dev, evbit) == 0x28);
static_assert(offsetof(struct input_dev, keybit) == 0x30);
static_assert(offsetof(struct input_dev, dev.parent) == 0x290);
static_assert(offsetof(struct input_dev, dev.driver_data) == 0x2c8);
static_assert(offsetof(struct syna_tcm, frame_wait) == 0x448);
static_assert(offsetof(struct syna_tcm, frame_available) == 0x468);
static_assert(offsetof(struct syna_tcm, pm_resume_completion) == 0x558);
static_assert(offsetof(struct syna_tcm, pm_resume_wait_enabled) == 0x578);
static_assert(offsetof(struct syna_tcm, pm_resume_wait_bypass) == 0x57c);
static_assert(offsetof(struct syna_tcm, input) == 0x3b0);
static_assert(offsetof(struct syna_tcm, max_x) == 0x3b8);
static_assert(offsetof(struct syna_tcm, max_y) == 0x3bc);
static_assert(offsetof(struct syna_tcm, irq_wake_enabled) == 0x2f4);
static_assert(offsetof(struct syna_tcm, suspend_skip_sleep) == 0x580);
static_assert(offsetof(struct syna_tcm, lowpwr_gesture_available) == 0x581);
static_assert(offsetof(struct syna_tcm, gesture_config_05b0) == 0x5b0);
static_assert(offsetof(struct syna_tcm, gesture_config_05b8) == 0x5b8);
static_assert(offsetof(struct syna_tcm, gesture_config_05c4) == 0x5c4);
static_assert(offsetof(struct syna_tcm, touch_level_low) == 0x5fc);
static_assert(offsetof(struct syna_tcm, touch_level_middle) == 0x600);
static_assert(offsetof(struct syna_tcm, touch_level_high) == 0x604);
static_assert(offsetof(struct syna_tcm, resume_gesture_mode_05d4) == 0x5d4);
static_assert(offsetof(struct syna_tcm, resume_state_05e8) == 0x5e8);
static_assert(offsetof(struct syna_tcm, resume_state_05ec) == 0x5ec);
static_assert(offsetof(struct syna_tcm, resume_state_05f0) == 0x5f0);
static_assert(offsetof(struct syna_tcm, resume_state_05f4) == 0x5f4);
static_assert(offsetof(struct syna_tcm, resume_rotation_0608) == 0x608);
static_assert(offsetof(struct syna_tcm, display_rotation) == 0x60c);
static_assert(offsetof(struct syna_tcm, charger_work) == 0x620);
static_assert(offsetof(struct syna_tcm, charger_queue) == 0x688);
static_assert(offsetof(struct syna_tcm, charger_notifier) == 0x690);
static_assert(offsetof(struct syna_tcm, event_data.mutex) == 0x2b8);
static_assert(offsetof(struct syna_tcm, frame_mutex) == 0x470);
static_assert(offsetof(struct syna_tcm, misc) == 0x4a0);
static_assert(offsetof(struct syna_tcm, connect) == 0x6a8);
static_assert(offsetof(struct syna_tcm, disconnect) == 0x6b0);
static_assert(offsetof(struct syna_tcm, resume) == 0x6c0);
static_assert(offsetof(struct syna_tcm, suspend) == 0x6c8);
static_assert(sizeof(struct syna_tcm) == 0x6d0);

/* Device vmlinux BTF confirms these kernel object layouts. */
static_assert(sizeof(struct device) == 0x390);
static_assert(offsetof(struct device, platform_data) == 0x90);
static_assert(sizeof(struct platform_device) == 0x3f0);
static_assert(offsetof(struct platform_device, dev) == 0x10);
static_assert(sizeof(struct miscdevice) == 0x50);
static_assert(offsetof(struct miscdevice, minor) == 0x00);
static_assert(offsetof(struct miscdevice, name) == 0x08);
static_assert(offsetof(struct miscdevice, fops) == 0x10);
static_assert(offsetof(struct miscdevice, parent) == 0x28);
static_assert(sizeof(struct work_struct) == 0x20);
static_assert(sizeof(struct timer_list) == 0x28);
static_assert(offsetof(struct delayed_work, timer) == 0x20);
static_assert(offsetof(struct delayed_work, wq) == 0x48);
static_assert(sizeof(struct delayed_work) == 0x68);
static_assert(offsetof(struct ufp_tp_ops_struct, pdev) == 0x00);
static_assert(offsetof(struct ufp_tp_ops_struct, single_tap_pending) == 0x08);
static_assert(offsetof(struct ufp_tp_ops_struct, single_tap_work) == 0x10);
static_assert(offsetof(struct ufp_tp_ops_struct, single_tap_queue) == 0x78);
static_assert(offsetof(struct ufp_tp_ops_struct, gesture_complete) == 0x80);
static_assert(offsetof(struct ufp_tp_ops_struct, pending_flags) == 0xa0);
static_assert(offsetof(struct ufp_tp_ops_struct, field_a0) == 0xa0);
static_assert(offsetof(struct ufp_tp_ops_struct, field_a1) == 0xa1);
static_assert(offsetof(struct ufp_tp_ops_struct, field_a2) == 0xa2);
static_assert(sizeof(struct ufp_tp_ops_struct) == 0xa8);

#endif
