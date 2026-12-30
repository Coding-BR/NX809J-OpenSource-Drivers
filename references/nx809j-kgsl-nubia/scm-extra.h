#include <linux/types.h>
extern int qcom_scm_kgsl_init_regs(u32 gpu_req);
extern int qcom_scm_pas_shutdown_retry(u32 peripheral);
extern int qcom_scm_kgsl_dcvs_tuning(u32 mingap, u32 penalty, u32 numbusy);
extern int qcom_scm_io_reset(void);
extern int qcom_scm_dcvs_reset(void);
extern int qcom_scm_dcvs_update(int level, s64 total_time, s64 busy_time);
extern int qcom_scm_dcvs_update_v2(int level, s64 total_time, s64 busy_time);
extern int qcom_scm_dcvs_update_ca_v2(int level, s64 total_time, s64 busy_time,
				      int context_count);
extern int qcom_scm_dcvs_init_ca_v2(phys_addr_t addr, size_t size);
extern bool qcom_scm_dcvs_core_available(void);
extern int qcom_scm_dcvs_init_v2(phys_addr_t addr, size_t size, int *version);
extern bool qcom_scm_dcvs_ca_available(void);
