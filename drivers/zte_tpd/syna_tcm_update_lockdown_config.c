// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* The stock image embeds its lockdown partition descriptor at 0x270. */
struct tcm_partition_view {
	u8 valid;
	u8 reserved_01[7];
	const u8 *data;
	u32 size;
	u32 reserved_14;
	u8 id;
};

struct tcm_image_lockdown_view {
	u32 image_size;
	u8 reserved_04[0x26c];
	struct tcm_partition_view lockdown;
};

static_assert(offsetof(struct tcm_image_lockdown_view, lockdown) == 0x270);
static_assert(offsetof(struct tcm_partition_view, data) == 0x08);
static_assert(offsetof(struct tcm_partition_view, size) == 0x10);
static_assert(offsetof(struct tcm_partition_view, id) == 0x18);

extern int syna_tcm_set_up_flash_access(struct tcm_dev *, struct tcm_flash_access *,
				       unsigned int, unsigned int);
extern int syna_tcm_read_flash_boot_config(struct tcm_dev *, struct tcm_flash_access *,
					   struct tcm_buffer *, unsigned int);
extern int syna_tcm_check_flash_block(struct tcm_dev *, struct tcm_flash_access *,
				      const struct tcm_partition_view *);
extern int syna_tcm_write_flash(struct tcm_dev *, struct tcm_flash_access *,
				unsigned int, const void *, unsigned int, unsigned int);

static void release_flash_buffer(struct tcm_buffer *buffer)
{
	struct device *device = syna_request_managed_device();

	if (device && buffer->data)
		devm_kfree(device, buffer->data);
}

/* No lockdown operation is performed on hardware during reconstruction. */
int syna_tcm_update_lockdown_config(struct tcm_dev *tcm,
				   const struct tcm_image_lockdown_view *image,
				   unsigned int delay_mode)
{
	struct tcm_flash_access access = {};
	struct tcm_buffer config = {};
	const struct tcm_partition_view *part;
	u32 timeout, delay, offset;
	int ret;

	if (!tcm || !image || !image->image_size)
		return -241;
	part = &image->lockdown;
	if (part->valid != 1 || !part->data || part->size < 8)
		return -241;
	timeout = delay_mode ? tcm->command_delay_ms : 0;
	delay = delay_mode ? tcm->timing_01e8 : 0;
	access.field_8c = 8;
	mutex_init((struct mutex *)access.buffer.mutex);
	mutex_init((struct mutex *)config.mutex);
	tcm->flash_update_flag_0388 = 1;
	ret = syna_tcm_set_up_flash_access(tcm, &access, timeout, delay);
	if (ret < 0)
		goto done;
	ret = syna_tcm_read_flash_boot_config(tcm, &access, &config, timeout);
	if (ret < 0)
		goto done;
	if (!config.data || config.data_length < 8) {
		ret = -EINVAL;
		goto done;
	}
	if (config.data[config.data_length - 7] & 0x80) {
		ret = 0;
		goto done;
	}
	ret = syna_tcm_check_flash_block(tcm, &access, part);
	if (ret <= 0)
		goto done;
	offset = part->size - 8;
	if (offset > U32_MAX - access.boot_config_start) {
		ret = -EINVAL;
		goto done;
	}
	ret = syna_tcm_write_flash(tcm, &access, access.boot_config_start + offset,
				   part->data + offset, 8, delay_mode);
	if (ret >= 0)
		ret = 8;
done:
	if (tcm->firmware_mode == 11)
		syna_tcm_switch_fw_mode(tcm, 1, delay);
	tcm->flash_update_flag_0388 = 0;
	release_flash_buffer(&config);
	release_flash_buffer(&access.buffer);
	return ret;
}
