// SPDX-License-Identifier: GPL-2.0-only
#include <linux/build_bug.h>
#include <linux/kernel.h>
#include <linux/stddef.h>
#include <linux/string.h>
#include <linux/slab.h>
#include "nbia_ring.h"

static_assert(sizeof(struct nbia_ring_item) == 88);
static_assert(offsetof(struct nbia_ring, items) == 8);
static_assert(offsetof(struct nbia_ring, counts) == 16);
static_assert(offsetof(struct nbia_ring, size) == 24);
static_assert(offsetof(struct nbia_ring, head) == 28);
static_assert(offsetof(struct nbia_ring, tail) == 32);
static_assert(offsetof(struct nbia_ring, add) == 40);
static_assert(sizeof(struct nbia_ring) == 128);

static int nbia_ring_invalid(void)
{
	printk(KERN_INFO "error, need thiz pointer\n");
	return -1;
}

bool isEquels(const struct nbia_ring_item *a, const struct nbia_ring_item *b)
{
	return a->identity[0] == b->identity[0] &&
	       a->identity[1] == b->identity[1] &&
	       a->identity[2] == b->identity[2] &&
	       a->identity[3] == b->identity[3];
}

int isEmpty(const struct nbia_ring *ring)
{
	if (!ring)
		return nbia_ring_invalid();
	return ring->head == ring->tail;
}

int isFull(const struct nbia_ring *ring)
{
	int head, tail, size;

	if (!ring)
		return nbia_ring_invalid();
	head = ring->head;
	tail = ring->tail;
	size = ring->size;
	return head == (tail + 1) % size;
}

int getCnt(const struct nbia_ring *ring)
{
	int difference;
	bool overflow;

	if (!ring)
		return nbia_ring_invalid();
	if (ring->tail == ring->head)
		return 0;
	if (ring->tail >= ring->head) {
		overflow = __builtin_sub_overflow(ring->tail, ring->head, &difference);
		if (((difference < 0) ^ overflow) || !difference)
			return -1;
		return difference;
	}
	difference = ring->tail - ring->head;
	return difference + ring->size;
}

int getSize(const struct nbia_ring *ring)
{
	if (!ring)
		return nbia_ring_invalid();
	return ring->size;
}

int setSize(struct nbia_ring *ring, int size)
{
	if (!ring)
		return printk(KERN_INFO "error, need thiz pointer\n");
	ring->size = size;
	return (int)(unsigned long)ring;
}

struct nbia_ring *addItem(struct nbia_ring *ring, const struct nbia_ring_item *item)
{
	struct nbia_ring_item *destination;
	int next;

	if (!ring)
		return (struct nbia_ring *)(unsigned long)(unsigned int)
			printk(KERN_INFO "error, need thiz pointer\n");
	next = (ring->tail + 1) % ring->size;
	if (next == ring->head)
		ring->head = (next + 1) % ring->size;
	destination = (struct nbia_ring_item *)ring->items + ring->tail;
	destination->identity[0] = item->identity[0];
	destination->identity[1] = item->identity[1];
	destination->identity[2] = item->identity[2];
	destination->identity[3] = item->identity[3];
	destination->payload[0] = item->payload[0];
	destination->payload[1] = item->payload[1];
	destination->payload[2] = item->payload[2];
	destination->payload[3] = item->payload[3];
	destination->payload[4] = item->payload[4];
	destination->payload[5] = item->payload[5];
	destination->payload[6] = item->payload[6];
	destination->payload[7] = item->payload[7];
	destination->payload[8] = item->payload[8];
	ring->tail = next;
	return ring;
}

void *clear(struct nbia_ring *ring)
{
	void *result;

	if (!ring)
		return (void *)(unsigned long)(unsigned int)
			printk(KERN_INFO "error, need thiz pointer\n");
	memset(ring->items, 0, sizeof(struct nbia_ring_item) * ring->size);
	result = memset(ring->counts, 0, sizeof(*ring->counts) * ring->size);
	ring->head = 0;
	ring->tail = 0;
	return result;
}

struct nbia_ring *debug(struct nbia_ring *ring, u16 enabled)
{
	if (!ring)
		return (struct nbia_ring *)(unsigned long)(unsigned int)
			printk(KERN_INFO "error, need thiz pointer\n");
	ring->flags = enabled;
	return ring;
}

void dumpToBuf(void)
{
}

int print(const struct nbia_ring_item *item, int index, int count)
{
	return printk(KERN_INFO " item idx:%d - %d, %d, %d, %d  - %d\n",
		      index, item->identity[0], item->identity[1],
		      item->identity[2], item->identity[3], count);
}

int printAttr(struct nbia_ring *ring)
{
	int i;

	if (!ring)
		return printk(KERN_INFO "error, need thiz pointer\n");
	printk(KERN_INFO "      ");
	for (i = 0; i < ring->size; i++)
		printk(KERN_INFO " %d", ring->counts[i]);
	return printk(KERN_INFO "\n");
}

int getMostFrequent(struct nbia_ring *ring, struct nbia_ring_item *item)
{
	int i, j, best = -1, best_count = 0;

	if (!ring)
		return nbia_ring_invalid();
	if (!item) {
		printk(KERN_INFO "Error, output item is NULL!\n");
		return -2;
	}
	if (ring->head == ring->tail) {
		printk(KERN_INFO "error, get most frequent on empty.\n");
		return -3;
	}
	for (i = 0; i < ring->size; i++)
		ring->counts[i] = 1;
	if (ring->flags > 0) {
		printk(KERN_INFO "      mFront:%d  mRear:%d\n", ring->head, ring->tail);
		printAttr(ring);
	}
	i = ring->tail > 0 ? ring->tail - 1 : ring->size - 1;
	while (i != ring->head) {
		if (ring->flags > 0)
			printk(KERN_INFO " rear:%d (%d, %d, %d)\n", i,
			       ring->items[i].identity[0], ring->items[i].identity[1],
			       ring->items[i].identity[2]);
		if (ring->counts[i] > 0) {
			for (j = ring->head; j != i; j = (j + 1) % ring->size) {
				if (ring->flags > 0)
					printk(KERN_INFO "    i:%d (%d, %d, %d)\n", j,
					       ring->items[j].identity[0], ring->items[j].identity[1],
					       ring->items[j].identity[2]);
				if (isEquels(&ring->items[i], &ring->items[j])) {
					ring->counts[i]++;
					ring->counts[j] = 0;
					if (ring->flags > 0)
						printk(KERN_INFO "      vote %d to %d\n", j, i);
				}
			}
			i = i > 0 ? i - 1 : ring->size - 1;
			if (ring->flags > 0) {
				printAttr(ring);
				printk(KERN_INFO "        next rear:%d\n", i);
			}
		} else {
			i = i > 0 ? i - 1 : ring->size - 1;
		}
	}
	i = ring->tail;
	do {
		if (ring->counts[i] > best_count) {
			best_count = ring->counts[i];
			best = i;
		}
		i = i > 0 ? i - 1 : ring->size - 1;
	} while (i != ring->head);
	if (best < 0)
		return -3;
	*item = ring->items[best];
	if (ring->flags > 0)
		printk(KERN_INFO "      most frequent index:%d value:%d (%d,%d,%d,%d)\n",
		       best, best_count, item->identity[0], item->identity[1],
		       item->identity[2], item->identity[3]);
	return 0;
}

int dump(struct nbia_ring *ring)
{
	struct nbia_ring_item most = {};
	int i, result;

	if (!ring)
		return printk(KERN_INFO "error, need thiz pointer\n");
	result = getMostFrequent(ring, &most);
	if (ring->flags > 0) {
		result = printk(KERN_INFO "RingBuffer:%p front:%d, rear:%d, size:%d, cnt:%d, isFull:%d, isEmpty:%d\n",
		       ring, ring->head, ring->tail, ring->size, ring->get_count(ring),
		       ring->is_full(ring), ring->is_empty(ring));
	}
	if (ring->head != ring->tail) {
		for (i = ring->head; i != ring->tail; i = (i + 1) % ring->size)
			result = print(&ring->items[i], i, ring->counts[i]);
	}
	return result;
}

struct nbia_ring *createRingBuffer(int size)
{
	struct nbia_ring *ring;

	if (size <= 1) {
		printk(KERN_INFO "error, size must > 2, but %d\n", size);
		return NULL;
	}
	ring = kzalloc(sizeof(*ring), GFP_KERNEL);
	if (!ring)
		return NULL;
	ring->items = kcalloc(size, sizeof(*ring->items), GFP_KERNEL);
	ring->counts = kcalloc(size, sizeof(*ring->counts), GFP_KERNEL);
	if (!ring->items || !ring->counts) {
		kfree(ring->counts);
		kfree(ring->items);
		kfree(ring);
		return NULL;
	}
	ring->size = size;
	ring->add = addItem;
	ring->dump = dump;
	ring->dump_to_buf = dumpToBuf;
	ring->clear = clear;
	ring->get_count = getCnt;
	ring->get_size = getSize;
	ring->set_size = setSize;
	ring->is_empty = isEmpty;
	ring->is_full = isFull;
	ring->debug = debug;
	ring->most_frequent = getMostFrequent;
	printk(KERN_INFO "ringbuffer %p be created size:%d\n", ring, size);
	return ring;
}

void destroyRingBuffer(struct nbia_ring *ring)
{
	if (!ring) {
		nbia_ring_invalid();
		return;
	}
	kfree(ring->counts);
	ring->counts = NULL;
	kfree(ring->items);
	ring->items = NULL;
	printk(KERN_INFO "ringbuffer %p be destroyed\n", ring);
	kfree(ring);
}
