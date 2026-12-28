/* SPDX-License-Identifier: GPL-2.0-only */
#include <linux/types.h>
extern int qcom_scm_get_tz_log_feat_id(u64 *version);
extern int qcom_scm_get_tz_feat_id_version(u64 feat_id, u64 *version);
extern int qcom_scm_register_qsee_log_buf(phys_addr_t buf, size_t len);
extern int qcom_scm_query_encrypted_log_feature(u64 *enabled);
extern int qcom_scm_request_encrypted_log(phys_addr_t buf, size_t len,
		uint32_t log_id, bool is_full_tz_logs_supported,
		bool is_full_tz_logs_enabled);
extern int qcom_scm_query_log_status(u64 *status);
/* Inferred from the NX809J tz_log call site; provider prototype unverified. */
extern int qcom_scm_query_tz_time(u64 *ticks, u32 *frequency);
