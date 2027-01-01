/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define AW_CHANNEL_NUM_MAX 8
#define AW_TURE 1
#define AW_FALSE 0
#define AW_OK 0
#define AW_ERR 1
#define TRIGGER_FAR 0
#define GFP_KERNEL 0
#define EV_KEY 1
#define EV_SYN 2
#define KEY_F1 3
#define KEY_F7 4
#define KEY_F8 5
#define ABS_DISTANCE 6
#define AWLOGE(...) ((void)0)
#define AWLOGI(...) ((void)0)

struct input_dev {
	const char *name;
	unsigned long evbit[1], keybit[1];
	int state;
};
struct aw_channels_info {
	uint8_t used;
	uint32_t last_channel_info;
	struct input_dev *input;
	char name[30];
};
struct aw9620x {
	void *dev;
	unsigned int sar_num, channel_use_flag;
	struct aw_channels_info *channels_arr;
};

static struct aw_channels_info channels[AW_CHANNEL_NUM_MAX];
static struct input_dev inputs[AW_CHANNEL_NUM_MAX];
static int alloc_fail, register_fail, array_fail, alloc_count, register_count;

static void *devm_kzalloc(void *dev, size_t size, int flags)
{
	(void)dev;
	(void)flags;
	assert(size == sizeof(channels));
	return array_fail ? NULL : channels;
}
static struct input_dev *input_allocate_device(void)
{
	int i = alloc_count++;
	assert(i < AW_CHANNEL_NUM_MAX);
	if (i == alloc_fail)
		return NULL;
	inputs[i].state = 1;
	return &inputs[i];
}
static int input_register_device(struct input_dev *input)
{
	assert(input->state == 1);
	if (register_count++ == register_fail)
		return -1;
	input->state = 2;
	return 0;
}
static void input_free_device(struct input_dev *input)
{
	assert(input && input->state == 1);
	input->state = 0;
}
static void input_unregister_device(struct input_dev *input)
{
	assert(input && input->state == 2);
	input->state = 0;
}
static void set_bit(unsigned int bit, unsigned long *map)
{
	*map |= 1UL << bit;
}
#define __set_bit set_bit
static void input_set_abs_params(struct input_dev *input, int code,
				int min, int max, int fuzz, int flat)
{
	assert(input && input->state == 1 && code == ABS_DISTANCE);
	assert(min == -1 && max == 100 && !fuzz && !flat);
}

#include "candidate_input.inc"

int main(void)
{
	unsigned int mask, sar, cases = 0;
	int af, rf, df, ret, i;

	for (mask = 0; mask < 256; mask++)
	for (sar = 0; sar < 2; sar++)
	for (af = -1; af < AW_CHANNEL_NUM_MAX; af++)
	for (rf = -1; rf < AW_CHANNEL_NUM_MAX; rf++)
	for (df = 0; df < 2; df++) {
		struct aw9620x dev = { .sar_num = sar, .channel_use_flag = mask };
		memset(channels, 0, sizeof(channels));
		memset(inputs, 0, sizeof(inputs));
		alloc_fail = af;
		register_fail = rf;
		array_fail = df;
		alloc_count = register_count = 0;
		ret = aw9620x_input_init(&dev);
		{
			int used = 0;
			for (i = 0; i < AW_CHANNEL_NUM_MAX; i++)
				used += !!(mask & (1U << i));
			assert((ret != 0) == (df || (af >= 0 && af < used) ||
					     (rf >= 0 && rf < used)));
			if (!ret) {
				assert(dev.channels_arr == channels);
				assert(register_count == used);
			}
		}
		aw9620x_input_unregister(&dev, AW_CHANNEL_NUM_MAX);
		aw9620x_input_unregister(&dev, AW_CHANNEL_NUM_MAX);
		for (i = 0; i < AW_CHANNEL_NUM_MAX; i++) {
			assert(!inputs[i].state);
			assert(!channels[i].input);
		}
		cases++;
	}
	printf("%u\n", cases);
	return 0;
}
