// SPDX-License-Identifier: GPL-2.0-only
#ifndef KMPARAM_HOST_STUBS_H
#define KMPARAM_HOST_STUBS_H
#include <stdbool.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#define __init
#define __exit
#define module_param(...)
#define module_param_named(...)
#define EXPORT_SYMBOL(...)
#define MODULE_LICENSE(...)
#define MODULE_DESCRIPTION(...)
#define module_init(...)
#define module_exit(...)
static inline void host_printk(const char *format, ...)
{
	(void)format;
}
#define printk(...) host_printk(__VA_ARGS__)
#define pr_err(...) host_printk(__VA_ARGS__)
#endif
