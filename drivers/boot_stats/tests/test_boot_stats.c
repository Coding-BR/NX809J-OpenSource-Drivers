// SPDX-License-Identifier: GPL-2.0-only
#define BOOT_STATS_HOST_TEST
#include "../boot_stats.c"
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

static struct device_node nodes[] = {{1}, {2}};
static u32 registers[] = {100, 200, 30, 80};
static u32 timer = 1234, address = 1;
static int failure, references, mappings, reads, logs;
static char output[1024];

struct device_node *of_find_compatible_node(struct device_node *from,
	const char *type, const char *compat)
{
	int id;
	assert(!from && !type);
	if (!strcmp(compat, "qcom,msm-imem-boot_stats"))
		id = 1;
	else {
		assert(!strcmp(compat, "qcom,mpm2-sleep-counter"));
		id = 2;
	}
	if (failure == id)
		return NULL;
	references++;
	return &nodes[id - 1];
}
void *of_iomap(struct device_node *node, int index)
{
	assert(index == 0);
	if ((node->id == 1 && failure == 3) ||
	    (node->id == 2 && failure == 6))
		return NULL;
	mappings++;
	return node->id == 1 ? (void *)registers : (void *)&timer;
}
void of_node_put(struct device_node *node)
{
	assert(node && references > 0);
	references--;
}
int of_property_read_u32(struct device_node *node, const char *name, u32 *value)
{
	assert(node->id == 2 && !strcmp(name, "clock-frequency"));
	if (failure == 4)
		return -EINVAL;
	*value = 19200000;
	return 0;
}
const u32 *of_get_address(struct device_node *node, int index, void *size, void *flags)
{
	assert(node->id == 2 && index == 0 && !size && !flags);
	return failure == 5 ? NULL : &address;
}
u32 readl_relaxed(const void *p)
{
	const unsigned char *start = (const unsigned char *)registers;
	u32 value;
	assert(p == &timer || ((const unsigned char *)p >= start &&
	       (const unsigned char *)p < start + sizeof(registers)));
	memcpy(&value, p, sizeof(value));
	reads++;
	return value;
}
void iounmap(void *p)
{
	assert((p == registers || p == &timer) && mappings > 0);
	mappings--;
}
void test_log(const char *format, ...)
{
	va_list args;
	size_t used = strlen(output);
	va_start(args, format);
	vsnprintf(output + used, sizeof(output) - used, format, args);
	va_end(args);
	logs++;
}
static void run_case(int fail)
{
	int result;
	failure = fail;
	references = mappings = reads = logs = 0;
	output[0] = 0;
	result = boot_stats_init();
	assert(references == 0 && mappings == 0);
	if (fail) {
		assert(result == -ENODEV && reads == 0);
	} else {
		assert(result == 0 && reads == 5 && logs == 5);
		assert(strstr(output, "start count = 100"));
		assert(strstr(output, "end count = 200"));
		if (registers[2] == 30)
			assert(strstr(output, "load kernel count = 50"));
		assert(strstr(output, "timestamp = 1234"));
		assert(strstr(output, "frequency = 19200000"));
	}
	boot_stats_exit();
}
int main(void)
{
	int i;
	for (i = 0; i <= 6; i++)
		run_case(i);
	registers[2] = 90;
	run_case(0);
	assert(strstr(output, "load kernel count = 4294967286"));
	puts("boot_stats: 8 host scenarios passed");
	return 0;
}
