// SPDX-License-Identifier: GPL-2.0-only
/* The NX809J clears eleven flags, leaving the byte at 0x5b untouched. */
void tpd_clean_all_event(void)
{
	for (unsigned int i = 0; i < ARRAY_SIZE(point_report_info); i++) {
		struct point_info_struct *p = &point_report_info[i];

		p->field_80 = 0;
		p->reserved_0051[0] = 0;
		p->reserved_0051[1] = 0;
		p->field_83 = 0;
		p->field_84 = 0;
		for (int j = 0; j < 6; j++)
			p->reserved_0055[j] = 0;
		p->ghost_count = 0;
		p->ghost_active = 0;
	}
}
EXPORT_SYMBOL_GPL(tpd_clean_all_event);
