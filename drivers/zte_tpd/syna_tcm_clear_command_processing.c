// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_tcm_clear_command_processing(struct tcm_dev *tcm)
{
	if (tcm && tcm->terminate)
		tcm->terminate(tcm);
}
