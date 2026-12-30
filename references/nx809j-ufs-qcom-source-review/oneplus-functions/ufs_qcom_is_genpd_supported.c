// SPDX-License-Identifier: GPL-2.0-only
static inline bool ufs_qcom_is_genpd_supported(struct ufs_hba *hba)
{
	struct ufs_qcom_host *host = ufshcd_get_variant(hba);
	struct phy *phy = host->generic_phy;

	return !(IS_ERR_OR_NULL(hba->dev->pm_domain) ||
		 IS_ERR_OR_NULL(phy->dev.parent) ||
		 IS_ERR_OR_NULL(phy->dev.parent->pm_domain));
}
