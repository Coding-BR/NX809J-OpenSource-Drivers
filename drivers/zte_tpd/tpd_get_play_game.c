// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int tpd_get_play_game(struct ztp_device *cdev)
{
	struct syna_tcm *tcm = cdev->syna;

	cdev->play_game_value = tcm->play_game_mode;
	return 0;
}
