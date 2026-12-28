// SPDX-License-Identifier: GPL-2.0-only
/*
 * Module metadata and parameter registrations recovered from the stock ELF.
 * The build script copies the scoped implementation beside this file.
 */
#include "pm_debug_scoped.c"

static int msm_pm_debug_mask = 1;
static int showmodemsleep, showmodemawake, showmodemsleeporawake, showphyslinktime;

#define PM_PARAM_OPS(name, setter, getter) \
	static const struct kernel_param_ops name = { .set = setter, .get = getter }

PM_PARAM_OPS(showmodemsleep_ops, NULL, pm_modem_sleep_time_show);
PM_PARAM_OPS(showmodemawake_ops, NULL, pm_modem_awake_time_show);
PM_PARAM_OPS(showmodemsleeporawake_ops, NULL, pm_modem_sleep_or_awake_show);
PM_PARAM_OPS(showphyslinktime_ops, NULL, pm_modem_phys_link_time_show);
PM_PARAM_OPS(tcp_param_ops, notify_tcp_param_change, param_get_int);
PM_PARAM_OPS(zswscnoff_state_ops, param_set_sleep_zswscnoff_state, param_get_int);
PM_PARAM_OPS(zswaod_state_ops, param_set_aod_state, param_get_int);
PM_PARAM_OPS(zsw_trigger_wakepercent_ops, param_set_trigger_wakepercent, param_get_int);
PM_PARAM_OPS(zsw_time_screen_off_ops, param_set_time_screen_off, param_get_int);
PM_PARAM_OPS(zsw_time_subsyswake_ops, param_set_time_subsyswake, param_get_int);
PM_PARAM_OPS(zsw_time_nexttrigger_ops, param_set_time_nexttrigger, param_get_int);
PM_PARAM_OPS(zsw_forcetrigger_which_ops, param_set_forcetrigger_which, param_get_int);

module_param_named(debug_mask, msm_pm_debug_mask, int, 0664);
module_param_cb(showmodemsleep, &showmodemsleep_ops, &showmodemsleep, 0644);
module_param_cb(showmodemawake, &showmodemawake_ops, &showmodemawake, 0644);
module_param_cb(showmodemsleeporawake, &showmodemsleeporawake_ops, &showmodemsleeporawake, 0644);
module_param_cb(showphyslinktime, &showphyslinktime_ops, &showphyslinktime, 0644);
module_param_named(zte_enableRecord, mEnableRrecordFlag_ZTE, int, 0664);
module_param_cb(tcp_output_debug, &tcp_param_ops, &tcp_output_debug, 0664);
module_param_named(sleep_zswresumeparam_mask, sleep_zswresumeparam_mask, int, 0644);
module_param_cb(sleep_zswscnoff_state, &zswscnoff_state_ops, &sleep_zswscnoff_state, 0644);
module_param_cb(sleep_zswaod_state, &zswaod_state_ops, &sleep_zswaod_state, 0644);
module_param_cb(trigger_wakepercent, &zsw_trigger_wakepercent_ops, &trigger_wakepercent, 0644);
module_param_cb(time_screen_off, &zsw_time_screen_off_ops, &time_screen_off, 0644);
module_param_cb(time_subsyswake, &zsw_time_subsyswake_ops, &time_subsyswake, 0644);
module_param_cb(time_nexttrigger, &zsw_time_nexttrigger_ops, &time_nexttrigger, 0644);
module_param_cb(forcetrigger_which, &zsw_forcetrigger_which_ops, &forcetrigger_which, 0644);

EXPORT_SYMBOL(can_glink_output);
EXPORT_SYMBOL(can_qrtr_output);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("pm sleep wake time for zte");
MODULE_ALIAS("platform:zte_pm_debug_vendor");
