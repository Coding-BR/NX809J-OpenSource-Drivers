// SPDX-License-Identifier: GPL-2.0-only
// Type-only probe. Never linked or installed as a module.
#include <linux/module.h>
#include "qcom_scm.h"
#include "qtee_shmbridge.h"

bool qcom_scm_is_available(void) { return false; }
EXPORT_SYMBOL_GPL(qcom_scm_is_available);
bool qcom_scm_ice_available(void) { return false; }
EXPORT_SYMBOL_GPL(qcom_scm_ice_available);
int qcom_scm_config_set_ice_key(uint32_t index, phys_addr_t paddr, size_t size,
				uint32_t cipher, unsigned int data_unit, unsigned int ce) { return 0; }
EXPORT_SYMBOL_GPL(qcom_scm_config_set_ice_key);
int qcom_scm_clear_ice_key(uint32_t index, unsigned int ce) { return 0; }
EXPORT_SYMBOL_GPL(qcom_scm_clear_ice_key);
int qcom_scm_derive_sw_secret(phys_addr_t paddr_key, size_t size_key,
			      phys_addr_t paddr_secret, size_t size_secret) { return 0; }
EXPORT_SYMBOL_GPL(qcom_scm_derive_sw_secret);
int qcom_scm_ice_set_key(u32 index, const u8 *key, u32 key_size,
			 enum qcom_scm_ice_cipher cipher, u32 data_unit_size) { return 0; }
EXPORT_SYMBOL_GPL(qcom_scm_ice_set_key);
int32_t qtee_shmbridge_allocate_shm(size_t size, struct qtee_shm *shm) { return 0; }
EXPORT_SYMBOL_GPL(qtee_shmbridge_allocate_shm);
void qtee_shmbridge_free_shm(struct qtee_shm *shm) {}
EXPORT_SYMBOL_GPL(qtee_shmbridge_free_shm);
void qtee_shmbridge_flush_shm_buf(struct qtee_shm *shm) {}
EXPORT_SYMBOL_GPL(qtee_shmbridge_flush_shm_buf);
void qtee_shmbridge_inv_shm_buf(struct qtee_shm *shm) {}
EXPORT_SYMBOL_GPL(qtee_shmbridge_inv_shm_buf);
