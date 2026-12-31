// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

/* Partial layout of the flash-access descriptor used by the stock callers. */
struct tcm_flash_access {
	u8 reserved_00[0x20];
	struct tcm_boot_info *boot_info;
	u32 erase_page_size;
	u32 write_block_size;
	u32 max_write_payload_size;
	u8 reserved_34[0x08];
	u32 v3_page_size;
	u8 reserved_40[0x48];
	u8 feature_88;
};
static_assert(offsetof(struct tcm_flash_access, boot_info) == 0x20);
static_assert(offsetof(struct tcm_flash_access, erase_page_size) == 0x28);
static_assert(offsetof(struct tcm_flash_access, write_block_size) == 0x2c);
static_assert(offsetof(struct tcm_flash_access, max_write_payload_size) == 0x30);
static_assert(offsetof(struct tcm_flash_access, v3_page_size) == 0x3c);
static_assert(offsetof(struct tcm_flash_access, feature_88) == 0x88);
static_assert(offsetof(struct tcm_dev, boot_info) == 0xe0);

int syna_tcm_set_up_flash_access(struct tcm_dev *tcm, struct tcm_flash_access *access,
				unsigned int timeout_ms, unsigned int delay_ms)
{
	struct tcm_identification_info id = {};
	const u8 *ident;
	unsigned int i;
	u32 write_size, erase_size;
	int ret;

	if (!tcm || !access)
		return -241;

	ret = syna_tcm_identify(tcm, &id, timeout_ms);
	if (ret < 0)
		return ret;
	if (id.mode == 1) {
		ret = syna_tcm_switch_fw_mode(tcm, 11, delay_ms);
		if (ret < 0)
			return ret;
	}
	if (tcm->firmware_mode != 11)
		return ret;

	ident = (const u8 *)&tcm->identification_info;
	for (i = 0; i < 16; i++) {
		if (ident[2 + i] != ':')
			continue;
		if (i > 12)
			return -EINVAL;
		if (ident[5 + i] & 0x20)
			access->feature_88 = 1;
	}

	access->boot_info = &tcm->boot_info;
	ret = syna_tcm_get_boot_info(tcm, access->boot_info, timeout_ms);
	if (ret < 0)
		return ret;

	access->write_block_size = 2 * tcm->boot_info.write_block_size_words;
	access->erase_page_size = 2 * get_unaligned_le16(tcm->boot_info.erase_page_size_words);
	access->max_write_payload_size = get_unaligned_le16(tcm->boot_info.max_write_payload_size);
	write_size = access->write_block_size;
	erase_size = access->erase_page_size;
	if (tcm->max_write_size && write_size > tcm->max_write_size)
		access->write_block_size = tcm->max_write_size;
	else if (!write_size)
		return -241;
	if (!erase_size)
		return -241;
	if (tcm->boot_info.version == 3)
		access->v3_page_size = erase_size * tcm->boot_info.v3_page_size_words;
	return 0;
}
