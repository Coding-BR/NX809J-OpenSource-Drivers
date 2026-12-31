// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_tcm_v1_terminate(struct tcm_dev *tcm)
{
	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n", "syna_tcm_v1_terminate");
		return;
	}
	if (tcm->command_status != 1)
		return;
	printk("\0016[info ] %s: Terminate the processing of command %02X\n\n",
	       "syna_tcm_v1_terminate", tcm->command_code);
	tcm->command_status = 2;
	if (!completion_done(&tcm->command_completion))
		complete(&tcm->command_completion);
}
