// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_ghost_check_reset(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	syna_dev_free_input_events(tcm);
	syna_spi_hw_reset(tcm->hw_if);
	syna_recovery_game_mode_after_reset(tcm);
	syna_dev_set_screen_on_fp_mode(tcm, 0);
	printk(KERN_INFO "[info ] %s: SYNA_ghost_reset success", __func__);
	return 0;
}
