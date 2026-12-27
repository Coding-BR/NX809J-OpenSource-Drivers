// SPDX-License-Identifier: GPL-2.0-only
int ufp_notifier_cb(int in_lp)
{
	change_tp_state(in_lp ? LCDCHANGE_ENTER_LP : LCDCHANGE_EXIT_LP);
	return 0;
}
EXPORT_SYMBOL(ufp_notifier_cb);
