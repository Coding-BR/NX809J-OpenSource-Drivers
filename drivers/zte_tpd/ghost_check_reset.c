// SPDX-License-Identifier: GPL-2.0-only
void ghost_check_reset(void)
{
	for (unsigned int i = 0; i < ARRAY_SIZE(point_report_info); i++) {
		point_report_info[i].ghost_count = 0;
		point_report_info[i].ghost_active = 0;
	}
}
