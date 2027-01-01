// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include "syna_tcm_testing_frame_test_impl.h"

int syna_tcm_testing_full_raw(struct tcm_dev *tcm, struct testing_item *item,
			      bool dual_firmware)
{
	return syna_testing_frame_test(tcm, item, dual_firmware, true);
}
