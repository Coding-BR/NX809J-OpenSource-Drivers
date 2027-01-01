/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _ZTE_TPD_FW_LAYOUT_H
#define _ZTE_TPD_FW_LAYOUT_H

struct tcm_fw_image_view {
	u32 image_size;
	u32 reserved_04;
	const u8 *image_data;
	union {
		struct tcm_partition_view partitions[24];
		struct {
			struct tcm_partition_view partition_0;
			struct tcm_partition_view firmware;
			struct tcm_partition_view partition_2;
			struct tcm_partition_view configuration;
		};
	};
};

static_assert(sizeof(struct tcm_fw_image_view) == 0x310);
static_assert(offsetof(struct tcm_fw_image_view, image_data) == 0x08);
static_assert(offsetof(struct tcm_fw_image_view, partitions) == 0x10);
static_assert(offsetof(struct tcm_fw_image_view, firmware) == 0x30);
static_assert(offsetof(struct tcm_fw_image_view, configuration) == 0x70);
#endif
