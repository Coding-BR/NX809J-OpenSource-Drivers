// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include <linux/crc32.h>
#include <linux/unaligned.h>

static const u8 partition_name_lens[] = {
	9, 15, 11, 8, 10, 12, 14, 13, 6, 6, 17, 4, 7, 4, 11, 4, 5,
	17, 17, 17, 15, 21, 16
};

static const char *const partition_names[] = {
	"APP_CODE", "APP_CODE_COPRO", "APP_CONFIG", "DISPLAY", "BOOT_CODE",
	"BOOT_CONFIG", "APP_PROD_TEST", "F35_APP_CODE", "FORCE", "GAMMA",
	"TEMPERATURE_GAMM", "LCM", "LOOKUP", "OEM", "OPEN_SHORT", "OTP",
	"PPDT", "ROMBOOT_APP_CODE", "TOOL_BOOT_CONFIG", "JSON_CONFIG_AREA",
	"CUSTOM_CS_AREA", "CUSTOM_LOCKDOWN_AREA", "CUSTOM_MTP_AREA"
};

static const char *const partition_labels[] = {
	"APP_CODE", "APP_CODE_COPRO", "APP_CONFIG", "DISPLAY", "BOOT_CODE",
	"BOOT_CONFIG", "APP_PROD_TEST", "F35_APP_CODE", "FORCE", "GAMMA",
	"TEMPERATURE_GAMM", "LCM", "LOOKUP", "OEM", "OPEN_SHORT", "OTP",
	"PPDT", "ROMBOOT_APP_CODE", "TOOL_BOOT_CONFIG", " ",
	"CUSTOM_CS_AREA", "CUSTOM_LOCKDOWN_AREA", "CUSTOM_MTP_AREA"
};

static_assert(ARRAY_SIZE(partition_names) == ARRAY_SIZE(partition_name_lens));
static_assert(ARRAY_SIZE(partition_names) == ARRAY_SIZE(partition_labels));
static_assert(ARRAY_SIZE(partition_names) < 24);

int syna_tcm_parse_fw_image(const u8 *image, u32 size,
			    struct tcm_fw_image_view *parsed)
{
	u32 count, i;

	if (!image || !parsed || !size) {
		printk("\0013[error] %s: %s\n", "syna_tcm_parse_fw_image",
		       !image ? "Invalid given data" : !parsed ?
		       "Invalid image blob to store the parsed data" : "Invalid image data");
		return -241;
	}

	memset(parsed, 0, sizeof(*parsed));
	parsed->image_size = size;
	parsed->image_data = image;
	/* Reject truncated headers before reading untrusted offsets. */
	if (size < 8)
		return -241;
	if (get_unaligned_le32(image) != 0x4818472b) {
		printk("\0013[error] %s: Invalid image file magic value\n",
		       "syna_tcm_parse_fw_image");
		return -241;
	}
	count = get_unaligned_le32(image + 4);
	if (count > (size - 8) / 4)
		return -241;

	for (i = 0; i < count; i++) {
		struct tcm_fw_partition_view *part;
		const u8 *header, *data;
		u32 offset = get_unaligned_le32(image + 8 + 4 * i);
		u32 magic, length, checksum, calculated, address;
		int index, id;

		if (offset > size || size - offset < 4)
			return -241;
		header = image + offset;
		magic = get_unaligned_le32(header);
		if (magic == 0xc1fb41d8) {
			if (size - offset < 8)
				return -241;
			length = get_unaligned_le32(header + 4);
			if (length > size - offset - 8)
				return -241;
			part = &parsed->partitions[20];
			part->valid = 1;
			part->data = header + 8;
			part->size = length;
			part->address = 0;
			part->id = 20;
			printk("\0016[info ] %s: AREA_TOOL_JSON area - size:%d\n",
			       "syna_tcm_save_flash_partition_data", length);
			printk("\0016[info ] %s: debug area:%d, address:%p size:%d\n",
			       "syna_tcm_parse_fw_image", 20, part, length);
			continue;
		}
		if (magic != 0x7c05e516)
			continue;
		if (size - offset < 36)
			return -241;
		for (index = ARRAY_SIZE(partition_names) - 1; index >= 0; index--) {
			size_t len = strnlen(partition_names[index], partition_name_lens[index]);

			if (!strncmp((const char *)header + 4, partition_names[index], len))
				break;
		}
		/* A single space maps to the stock sentinel and is skipped. */
		if (index < 0) {
			if (header[4] != ' ')
				printk("\0014[warn ] %s: Un-defined area string, %.*s\n",
				       "syna_tcm_save_flash_partition_data", 20, header + 4);
			continue;
		}
		id = index + 1;
		length = get_unaligned_le32(header + 28);
		if (length > size - offset - 36)
			return -241;
		data = header + 36;
		part = &parsed->partitions[id];
		if (id == 20) {
			part->valid = 1;
			part->data = data;
			part->size = length;
			part->address = 0;
			part->id = 20;
			printk("\0016[info ] %s: AREA_TOOL_JSON area - size:%d\n",
			       "syna_tcm_save_flash_partition_data", length);
			printk("\0016[info ] %s: debug area:%d, address:%p size:%d\n",
			       "syna_tcm_parse_fw_image", id, part, length);
			continue;
		}
		checksum = get_unaligned_le32(header + 32);
		calculated = ~crc32_le(~0U, data, length);
		if (checksum != calculated) {
			printk("\0013[error] %s: partition %s checksum error, image file: 0x%x (0x%x)\n",
			       "syna_tcm_save_flash_partition_data",
			       partition_labels[index], checksum, calculated);
			continue;
		}
		address = get_unaligned_le32(header + 24) * 2U;
		part->valid = 1;
		part->data = data;
		part->size = length;
		part->address = address;
		part->id = id;
		part->checksum = checksum;
		printk("\0016[info ] %s: %s area - address:0x%08x (%d), size:%d\n",
		       "syna_tcm_save_flash_partition_data", partition_labels[index],
		       address, address, length);
		printk("\0016[info ] %s: debug area:%d, address:%p size:%d\n",
		       "syna_tcm_parse_fw_image", id, part, length);
	}
	return 0;
}
