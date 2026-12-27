// SPDX-License-Identifier: GPL-2.0
#ifndef STM_HEARTBEAT_HOST_STUBS_H
#define STM_HEARTBEAT_HOST_STUBS_H
#include <stddef.h>
#include <stdint.h>
#include <errno.h>
#include <stdlib.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#define __init
#define __exit
#define notrace
#define GFP_KERNEL 0
#define CLOCK_MONOTONIC 1
#define HRTIMER_MODE_ABS 0
#define STM_USER 0
#define container_of(ptr, type, member) \
	((type *)((char *)(ptr) - offsetof(type, member)))
#define module_param(a, b, c)
#define module_init(a)
#define module_exit(a)
#define MODULE_LICENSE(a)
#define MODULE_DESCRIPTION(a)
#define MODULE_AUTHOR(a)
#define MODULE_VERSION(a)
#define pr_err(...) fprintf(stderr, __VA_ARGS__)
enum hrtimer_restart { HRTIMER_NORESTART, HRTIMER_RESTART };
struct hrtimer {
	enum hrtimer_restart (*function)(struct hrtimer *);
};
struct stm_source_data {
	char *name;
	unsigned int nr_chans;
	int type;
	int (*link)(struct stm_source_data *);
	void (*unlink)(struct stm_source_data *);
};
static inline int64_t ms_to_ktime(int64_t ms) { return ms * 1000000; }
char *kasprintf(int, const char *, ...);
void kfree(const void *);
void hrtimer_init(struct hrtimer *, int, int);
void hrtimer_start(struct hrtimer *, int64_t, int);
uint64_t hrtimer_forward_now(struct hrtimer *, int64_t);
int hrtimer_cancel(struct hrtimer *);
int stm_source_register_device(void *, struct stm_source_data *);
void stm_source_unregister_device(struct stm_source_data *);
long stm_source_write(struct stm_source_data *, unsigned int, const void *, size_t);
#endif
