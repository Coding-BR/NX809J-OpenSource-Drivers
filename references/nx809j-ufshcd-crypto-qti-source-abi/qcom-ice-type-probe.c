// SPDX-License-Identifier: GPL-2.0-only
// Type CRC probe only. This object is never linked as a module.
#include <linux/module.h>
#include "ice.h"

int qcom_ice_program_key_hwkm(struct qcom_ice *ice, u8 algorithm_id, u8 key_size,
                             const struct blk_crypto_key *bkey, u8 data_unit_size, int slot)
{
	return 0;
}
EXPORT_SYMBOL_GPL(qcom_ice_program_key_hwkm);

int qcom_ice_evict_key(struct qcom_ice *ice, int slot)
{
	return 0;
}
EXPORT_SYMBOL_GPL(qcom_ice_evict_key);

int qcom_ice_derive_sw_secret(struct qcom_ice *ice, const u8 wkey[],
                             unsigned int wkey_size, u8 sw_secret[BLK_CRYPTO_SW_SECRET_SIZE])
{
	return 0;
}
EXPORT_SYMBOL_GPL(qcom_ice_derive_sw_secret);
