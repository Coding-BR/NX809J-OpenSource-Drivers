// SPDX-License-Identifier: GPL-2.0-only
/* Reconstructed from the NX809J governor module. */
#include <linux/module.h>
#include "include/governor.h"

static int adreno_passive_get_target_freq(struct devfreq *df, unsigned long *freq)
{
	return 0;
}

static int adreno_passive_event_handler(struct devfreq *df, unsigned int event,
					void *data)
{
	return 0;
}

static struct devfreq_governor msm_adreno_ro = {
	.name = "msm-adreno-ro",
	.flags = DEVFREQ_GOV_FLAG_IMMUTABLE,
	.get_target_freq = adreno_passive_get_target_freq,
	.event_handler = adreno_passive_event_handler,
};

int msm_adreno_passive_init(void)
{
	return devfreq_add_governor(&msm_adreno_ro);
}

void msm_adreno_passive_exit(void)
{
	int ret = devfreq_remove_governor(&msm_adreno_ro);

	if (ret)
		pr_err("%s: failed remove governor %d\n", __func__, ret);
}

module_init(msm_adreno_passive_init);
module_exit(msm_adreno_passive_exit);
MODULE_LICENSE("GPL");
