/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _TPD_SYNA_SETTINGS_H
#define _TPD_SYNA_SETTINGS_H

#include "defs.h"

static inline u32 tpd_syna_command_delay(struct syna_tcm *tcm)
{
	struct syna_hw_interface *hw = tcm->hw_if;

	if (hw->irq_id && (hw->irq_enabled & 1))
		return 0;
	return tcm->tcm_dev->command_delay_ms;
}

#endif
