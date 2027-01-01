/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _ZTE_TPD_FW_LAYOUT_H
#define _ZTE_TPD_FW_LAYOUT_H

struct tcm_fw_partition_view {
	u8 valid;
	u8 reserved_01[7];
	const u8 *data;
	u32 size;
	u32 address;
	u8 id;
	u8 reserved_19[3];
	u32 checksum;
};

struct tcm_fw_image_view {
	u32 image_size;
	u32 reserved_04;
	const u8 *image_data;
	union {
		struct tcm_fw_partition_view partitions[24];
		struct {
			struct tcm_fw_partition_view partition_0;
			struct tcm_fw_partition_view firmware;
			struct tcm_fw_partition_view partition_2;
			struct tcm_fw_partition_view configuration;
		};
	};
};

static_assert(sizeof(struct tcm_fw_partition_view) == 0x20);
static_assert(offsetof(struct tcm_fw_partition_view, data) == 0x08);
static_assert(offsetof(struct tcm_fw_partition_view, size) == 0x10);
static_assert(offsetof(struct tcm_fw_partition_view, address) == 0x14);
static_assert(offsetof(struct tcm_fw_partition_view, id) == 0x18);
static_assert(offsetof(struct tcm_fw_partition_view, checksum) == 0x1c);
static_assert(sizeof(struct tcm_fw_image_view) == 0x310);
static_assert(offsetof(struct tcm_fw_image_view, image_data) == 0x08);
static_assert(offsetof(struct tcm_fw_image_view, partitions) == 0x10);
static_assert(offsetof(struct tcm_fw_image_view, firmware) == 0x30);
static_assert(offsetof(struct tcm_fw_image_view, configuration) == 0x70);
#endif
