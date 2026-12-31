// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_enable_predict_reading(struct tcm_dev *tcm, bool enable)
{
	if (!tcm) {
		printk("\0013[error] %s: Invalid tcm device handle\n",
		       "syna_tcm_enable_predict_reading");
		return -241;
	}
	tcm->predict_reading_enabled = enable;
	tcm->predict_reading_offset = 0;
	printk("\0016[info ] %s: Predicted reading is %s\n",
	       "syna_tcm_enable_predict_reading", enable ? "enabled" : "disabled");
	return 0;
}
