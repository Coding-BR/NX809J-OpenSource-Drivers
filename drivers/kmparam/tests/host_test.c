// SPDX-License-Identifier: GPL-2.0-only
#define KMPARAM_HOST_TEST
#include "../kmparam.c"
#include <assert.h>

int main(void)
{
	static const struct { const char *mode; unsigned int policy; } cases[] = {
		{ "normal", 0 }, { "ffbm-99", 1 }, { "charger", 3 },
		{ "recovery", 4 }, { "ffbm-02", 5 }, { "ffbm-02-extra", 5 },
		{ "other", 0 },
	};
	unsigned int i;

	assert(is_secboot_device() == -1);
	for (i = 0; i < sizeof(cases) / sizeof(cases[0]); i++) {
		boot_mode = (char *)cases[i].mode;
		assert(kmparam_init() == 0);
		assert(g_boot_mode == (int)cases[i].policy);
	}
	for (i = 0; i < 32; i++) {
		debug_policy = i;
		g_boot_mode = i;
		assert(socinfo_get_ftm_flag() == (i == 1));
		assert(socinfo_get_ffbm_flag() == (i == 5));
		assert(socinfo_get_charger_flag() == (i == 3));
		assert(zte_get_boot_mode() == (int)i);
		assert(is_kernel_log_driver_enabled() == !!(i & 1));
		assert(is_dm_verity_disabled() == !!(i & 2));
		assert(is_fastboot_enabled() == !!(i & 4));
		assert(is_kernel_log_limit_disabled() == !!(i & 8));
		assert(is_adb_tradefed_enabled() == !!(i & 16));
	}
	s2_warm_reset = 7;
	secboot_status = 2;
	assert(is_s2_warm_reset() == 7 && is_secboot_device() == 2);
	kmparam_exit();
	return 0;
}
