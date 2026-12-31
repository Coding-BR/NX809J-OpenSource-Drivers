// SPDX-License-Identifier: GPL-2.0-only
/* Minimal simulated layouts for testing the extracted helpers against stock.
 * Offsets are observed in machine_dlkm.ko; these are not kernel ABI definitions.
 */
struct device_node;
struct device { unsigned char pad[0x2e8]; struct device_node *of_node; };
struct snd_soc_card { unsigned char pad[0x310]; void *drvdata; };
struct snd_info_entry;
struct msm_common_pdata;
struct msm_asoc_mach_data {
	struct snd_info_entry *codec_root;
	struct msm_common_pdata *common_pdata;
};
static void *snd_soc_card_get_drvdata(struct snd_soc_card *card)
{
	return card->drvdata;
}
#define NULL ((void *)0)
#define dev_dbg(...) ((void)0)
#include "../../variants/nx809j-machine-index-review/machine_card_helpers.inc"
int nx809j_test_ssr_compare(struct device *dev, void *data)
{
	return msm_audio_ssr_compare(dev, data);
}
