// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void zte_reset_frame_list(struct syna_tcm *tcm)
{
	mutex_lock(&tcm->frame_mutex);
	memset(tcm->reserved_043c, 0, 8);
	memset(tcm->frame_storage, 0, 0x32000);
	mutex_unlock(&tcm->frame_mutex);
	pr_info("tpd: %s\n", __func__);
}
