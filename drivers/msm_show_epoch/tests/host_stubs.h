// SPDX-License-Identifier: GPL-2.0-only
#ifndef SHOW_EPOCH_HOST_STUBS_H
#define SHOW_EPOCH_HOST_STUBS_H
#include <stdint.h>
#include <stddef.h>
typedef uint64_t u64;
#define __init
int register_trace_android_vh_show_suspend_epoch_val(void (*)(void *, u64, u64), void *);
int register_trace_android_vh_show_resume_epoch_val(void (*)(void *, u64), void *);
void test_log(const char *, ...);
#define pr_info(...) test_log(__VA_ARGS__)
#define pr_err(...) test_log(__VA_ARGS__)
#define module_init(x)
#define MODULE_LICENSE(x)
#define MODULE_AUTHOR(x)
#define MODULE_DESCRIPTION(x)
#define MODULE_VERSION(x)
#endif
