/* Type-only ABI probe. Never load this module. */
#include <linux/module.h>
#include "scm_dcvs_declarations.h"
#include "linux/qtee_shmbridge.h"
int qcom_scm_io_reset(void) { return 0; }
EXPORT_SYMBOL(qcom_scm_io_reset);
bool qcom_scm_dcvs_core_available(void) { return false; }
EXPORT_SYMBOL(qcom_scm_dcvs_core_available);
bool qcom_scm_dcvs_ca_available(void) { return false; }
EXPORT_SYMBOL(qcom_scm_dcvs_ca_available);
int qcom_scm_dcvs_reset(void) { return 0; }
EXPORT_SYMBOL(qcom_scm_dcvs_reset);
int qcom_scm_dcvs_init_v2(phys_addr_t addr, size_t size, int *version) { return 0; }
EXPORT_SYMBOL(qcom_scm_dcvs_init_v2);
int qcom_scm_dcvs_init_ca_v2(phys_addr_t addr, size_t size) { return 0; }
EXPORT_SYMBOL(qcom_scm_dcvs_init_ca_v2);
int qcom_scm_dcvs_update(int level, s64 total_time, s64 busy_time) { return 0; }
EXPORT_SYMBOL(qcom_scm_dcvs_update);
int qcom_scm_dcvs_update_v2(int level, s64 total_time, s64 busy_time) { return 0; }
EXPORT_SYMBOL(qcom_scm_dcvs_update_v2);
int qcom_scm_dcvs_update_ca_v2(int level, s64 total_time, s64 busy_time,
                              int context_count) { return 0; }
EXPORT_SYMBOL(qcom_scm_dcvs_update_ca_v2);
bool qtee_shmbridge_is_enabled(void) { return false; }
EXPORT_SYMBOL(qtee_shmbridge_is_enabled);
int32_t qtee_shmbridge_allocate_shm(size_t size, struct qtee_shm *shm) { return 0; }
EXPORT_SYMBOL(qtee_shmbridge_allocate_shm);
void qtee_shmbridge_free_shm(struct qtee_shm *shm) { }
EXPORT_SYMBOL(qtee_shmbridge_free_shm);
MODULE_LICENSE("GPL");
