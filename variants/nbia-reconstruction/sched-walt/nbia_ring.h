/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_NBIA_RING_H
#define NX809J_NBIA_RING_H

#include <linux/types.h>

/* Layout recovered from the NX809J sched-walt module. */
struct nbia_ring_item {
	u32 identity[4];
	u64 payload[9];
};

struct nbia_ring {
	s16 flags;
	struct nbia_ring_item *items;
	int *counts;
	int size;
	int head;
	int tail;
	struct nbia_ring *(*add)(struct nbia_ring *, const struct nbia_ring_item *);
	int (*dump)(struct nbia_ring *);
	void (*dump_to_buf)(void);
	void *(*clear)(struct nbia_ring *);
	int (*get_count)(const struct nbia_ring *);
	int (*get_size)(const struct nbia_ring *);
	int (*set_size)(struct nbia_ring *, int);
	int (*is_empty)(const struct nbia_ring *);
	int (*is_full)(const struct nbia_ring *);
	struct nbia_ring *(*debug)(struct nbia_ring *, u16);
	int (*most_frequent)(struct nbia_ring *, struct nbia_ring_item *);
};

struct nbia_ring *createRingBuffer(int size);
void destroyRingBuffer(struct nbia_ring *ring);
struct nbia_ring *addItem(struct nbia_ring *ring, const struct nbia_ring_item *item);
void *clear(struct nbia_ring *ring);
bool isEquels(const struct nbia_ring_item *a, const struct nbia_ring_item *b);
int isEmpty(const struct nbia_ring *ring);
int isFull(const struct nbia_ring *ring);
int getCnt(const struct nbia_ring *ring);
int getSize(const struct nbia_ring *ring);
int setSize(struct nbia_ring *ring, int size);
struct nbia_ring *debug(struct nbia_ring *ring, u16 enabled);
int getMostFrequent(struct nbia_ring *ring, struct nbia_ring_item *item);
int dump(struct nbia_ring *ring);
void dumpToBuf(void);
int print(const struct nbia_ring_item *item, int index, int count);
int printAttr(struct nbia_ring *ring);

#endif
