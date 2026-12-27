// SPDX-License-Identifier: GPL-2.0-only
#ifndef BOOT_STATS_HOST_STUBS_H
#define BOOT_STATS_HOST_STUBS_H
#include <stdint.h>
#include <stddef.h>
#include <errno.h>
typedef uint32_t u32;
#define __init
#define __exit
#define __iomem
struct device_node { int id; };
struct device_node *of_find_compatible_node(struct device_node *, const char *, const char *);
void *of_iomap(struct device_node *, int);
void of_node_put(struct device_node *);
int of_property_read_u32(struct device_node *, const char *, u32 *);
const u32 *of_get_address(struct device_node *, int, void *, void *);
u32 readl_relaxed(const void *);
void iounmap(void *);
void test_log(const char *, ...);
#define pr_info(...) test_log(__VA_ARGS__)
#define pr_err(...) test_log(__VA_ARGS__)
#define module_init(fn)
#define module_exit(fn)
#define MODULE_LICENSE(x)
#define MODULE_AUTHOR(x)
#define MODULE_DESCRIPTION(x)
#define MODULE_VERSION(x)
#endif
