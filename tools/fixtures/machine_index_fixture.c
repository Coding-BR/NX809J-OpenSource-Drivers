// SPDX-License-Identifier: GPL-2.0-only
/* Standalone ARM64 test fixture for the extracted kernel helper. */
extern __SIZE_TYPE__ strlen(const char *);
extern char *strnstr(const char *, const char *, __SIZE_TYPE__);
#define EINVAL 22
#define pr_debug(...) ((void)0)
#include "../../variants/nx809j-machine-index-review/machine_index_enum.inc"
#include "../../variants/nx809j-machine-index-review/machine_index.inc"
int nx809j_test_machine_index(const char *name)
{
	return get_mi2s_tdm_auxpcm_intf_index(name);
}
