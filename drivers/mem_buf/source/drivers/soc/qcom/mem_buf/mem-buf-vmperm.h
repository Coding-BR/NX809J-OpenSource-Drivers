/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * Copyright (c) 2020-2021, The Linux Foundation. All rights reserved.
 * Copyright (c) 2022-2025 Qualcomm Innovation Center, Inc. All rights reserved.
 */

/*
 * Private mem_buf_vmperm definition split from mem-buf-dev.h.
 * Include only in translation units that access its members.
 */
#ifndef MEM_BUF_VMPERM_H
#define MEM_BUF_VMPERM_H

#include "mem-buf-dev.h"

/*
 * @kref - A refcount for @sgt and @sgt's private data, which
 *	is expected to contain a 'struct mem_buf_vmperm'
 * @rcu - Usage based off of mm/shrinker.c
 */
struct mem_buf_vmperm {
	struct list_head list;
	u32 flags;
	int current_vm_perms;
	u32 mapcount;
	int *vmids;
	int *perms;
	unsigned int nr_acl_entries;
	unsigned int max_acl_entries;
	struct dma_buf *dmabuf;
	struct sg_table *sgt;
	size_t size;
	gh_memparcel_handle_t memparcel_hdl;
	struct mutex lock;
	mem_buf_dma_buf_destructor dtor;
	void *dtor_data;
	void (*kref_release)(struct kref *kref);
	struct kref *kref;
	struct rcu_head rcu;
};

#endif /* MEM_BUF_VMPERM_H */
