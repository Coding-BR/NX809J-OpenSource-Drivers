// SPDX-License-Identifier: GPL-2.0-only
/* Experimental reconstruction of the NX809J boot-parameter module. */
#ifdef KMPARAM_HOST_TEST
#include "tests/host_stubs.h"
#else
#include <linux/init.h>
#include <linux/module.h>
#include <linux/string.h>
#endif

static int s2_warm_reset;
static int secboot_status = -1;
static unsigned int debug_policy;
static int g_boot_mode;
static char *boot_mode = "normal";

module_param(s2_warm_reset, int, 0444);
module_param(secboot_status, int, 0444);
module_param(debug_policy, uint, 0444);
module_param_named(mode, boot_mode, charp, 0444);

int socinfo_get_ftm_flag(void) { return g_boot_mode == 1; }
int socinfo_get_ffbm_flag(void) { return g_boot_mode == 5; }
int socinfo_get_charger_flag(void) { return g_boot_mode == 3; }
int zte_get_boot_mode(void) { return g_boot_mode; }
bool is_kernel_log_driver_enabled(void) { return debug_policy & 1; }
bool is_dm_verity_disabled(void) { return (debug_policy >> 1) & 1; }
bool is_fastboot_enabled(void) { return (debug_policy >> 2) & 1; }
bool is_kernel_log_limit_disabled(void) { return (debug_policy >> 3) & 1; }
bool is_adb_tradefed_enabled(void) { return (debug_policy >> 4) & 1; }
int is_secboot_device(void) { return secboot_status; }
int is_s2_warm_reset(void) { return s2_warm_reset; }

EXPORT_SYMBOL(socinfo_get_ftm_flag);
EXPORT_SYMBOL(socinfo_get_ffbm_flag);
EXPORT_SYMBOL(socinfo_get_charger_flag);
EXPORT_SYMBOL(zte_get_boot_mode);
EXPORT_SYMBOL(is_kernel_log_driver_enabled);
EXPORT_SYMBOL(is_dm_verity_disabled);
EXPORT_SYMBOL(is_fastboot_enabled);
EXPORT_SYMBOL(is_kernel_log_limit_disabled);
EXPORT_SYMBOL(is_adb_tradefed_enabled);
EXPORT_SYMBOL(is_secboot_device);
EXPORT_SYMBOL(is_s2_warm_reset);

static int __init kmparam_init(void)
{
	const char *message;

	printk("init parse_cmdline_and_export drv!\n");
	pr_err("boot_mode = %s \n", boot_mode);
	if (!strncmp(boot_mode, "ffbm-99", 7)) {
		g_boot_mode = 1;
		message = "\0016KERENEL:boot_mode:FTM\n";
	} else if (!strncmp(boot_mode, "ffbm-02", 7)) {
		g_boot_mode = 5;
		message = "\0016KERENEL:boot_mode:FFBM\n";
	} else if (!strncmp(boot_mode, "recovery", 8)) {
		g_boot_mode = 4;
		message = "\0016KERENEL:boot_mode:RECOVERY\n";
	} else if (!strncmp(boot_mode, "charger", 7)) {
		g_boot_mode = 3;
		message = "\0016KERENEL:boot_mode:CHARGER\n";
	} else {
		g_boot_mode = 0;
		message = "\0016KERENEL:boot_mode:DEFAULT NORMAL\n";
	}
	printk(message);
	pr_err("debug_policy = 0x%8x \n", debug_policy);
	return 0;
}

static void __exit kmparam_exit(void)
{
	printk("exit parse_cmdline_and_export drv!\n");
}

module_init(kmparam_init);
module_exit(kmparam_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("parse module param and export to other vendor module");
