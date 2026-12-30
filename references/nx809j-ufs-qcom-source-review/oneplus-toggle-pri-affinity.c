// SPDX-License-Identifier: GPL-2.0-only
static void ufs_qcom_toggle_pri_affinity(struct ufs_hba *hba, bool on)
{
	struct ufs_qcom_host *host = ufshcd_get_variant(hba);

	if (on && atomic_read(&host->therm_mitigation))
		return;

#if IS_ENABLED(CONFIG_SCHED_WALT)
	if (on) {
		/*
		 * Enforcing high IRQ CPUs is necessary for high I/O load
		 * conditions. A single doorbell that doesn't use ESI doesn't
		 * need this enforcement. Additionally, this enforcement is
		 * only applied if storage boost is enabled.
		 */
		if (host->esi_mask.bits[0] && host->enforce_high_irq_cpus)
			walt_set_enforce_high_irq_cpus(&host->esi_mask);
		sched_set_boost(STORAGE_BOOST);
	} else {
		if (host->esi_mask.bits[0] && host->enforce_high_irq_cpus)
			walt_unset_enforce_high_irq_cpus(&host->esi_mask);
		sched_set_boost(STORAGE_BOOST_DISABLE);
	}
#endif

	atomic_set(&host->hi_pri_en, on);
	ufs_qcom_set_affinity_hint(hba, on);
}
