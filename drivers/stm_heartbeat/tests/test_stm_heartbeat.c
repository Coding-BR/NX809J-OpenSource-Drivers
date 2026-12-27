// SPDX-License-Identifier: GPL-2.0
#include "../stm_heartbeat.c"
#include <assert.h>

static int alloc_calls, frees, fail_alloc, reg_calls, unreg_calls, fail_reg;
static int starts, cancels, forwards, writes;
static int64_t last_ns;
static struct stm_source_data *registered[32];
static unsigned int registered_count;

char *kasprintf(int flags, const char *fmt, ...)
{
	char buf[128], *p;
	va_list args;
	(void)flags;
	if (++alloc_calls == fail_alloc)
		return NULL;
	va_start(args, fmt);
	vsnprintf(buf, sizeof(buf), fmt, args);
	va_end(args);
	p = malloc(strlen(buf) + 1);
	assert(p);
	strcpy(p, buf);
	return p;
}
void kfree(const void *p)
{
	if (p) {
		frees++;
		free((void *)p);
	}
}
void hrtimer_init(struct hrtimer *t, int clock, int mode)
{
	assert(clock == CLOCK_MONOTONIC && mode == HRTIMER_MODE_ABS);
	t->function = NULL;
}
void hrtimer_start(struct hrtimer *t, int64_t ns, int mode)
{
	assert(t && t->function && mode == HRTIMER_MODE_ABS);
	starts++;
	last_ns = ns;
}
uint64_t hrtimer_forward_now(struct hrtimer *t, int64_t ns)
{
	assert(t);
	forwards++;
	last_ns = ns;
	return 1;
}
int hrtimer_cancel(struct hrtimer *t)
{
	assert(t);
	cancels++;
	return 0;
}
int stm_source_register_device(void *parent, struct stm_source_data *data)
{
	assert(!parent && data->name && data->nr_chans == 1);
	if (++reg_calls == fail_reg)
		return -EIO;
	assert(registered_count < 32);
	registered[registered_count++] = data;
	return 0;
}
void stm_source_unregister_device(struct stm_source_data *data)
{
	unsigned int i;
	for (i = 0; i < registered_count; i++)
		if (registered[i] == data) {
			registered[i] = registered[--registered_count];
			unreg_calls++;
			return;
		}
	assert(0 && "unregister without registration");
}
long stm_source_write(struct stm_source_data *data, unsigned int channel,
		      const void *buf, size_t len)
{
	assert(data && channel == 0 && len == sizeof str && !memcmp(buf, str, len));
	writes++;
	return (long)len;
}
static void reset(void)
{
	assert(registered_count == 0);
	alloc_calls = frees = fail_alloc = reg_calls = unreg_calls = fail_reg = 0;
	starts = cancels = forwards = writes = 0;
	last_ns = 0;
	nr_devs = 4;
	interval_ms = 10;
	memset(stm_heartbeat, 0, sizeof stm_heartbeat);
}
int main(void)
{
	reset();
	nr_devs = -1;
	assert(stm_heartbeat_init() == -EINVAL && !alloc_calls);
	reset();
	nr_devs = 33;
	assert(stm_heartbeat_init() == -EINVAL && !alloc_calls);
	reset();
	nr_devs = 0;
	assert(stm_heartbeat_init() == 0);
	stm_heartbeat_exit();
	reset();
	assert(stm_heartbeat_init() == 0 && registered_count == 4);
	assert(!strcmp(stm_heartbeat[2].data.name, "heartbeat.2"));
	interval_ms = 25;
	assert(stm_heartbeat_link(&stm_heartbeat[0].data) == 0);
	assert(starts == 1 && last_ns == 25000000);
	assert(stm_heartbeat_hrtimer_handler(&stm_heartbeat[0].hrtimer) == HRTIMER_RESTART);
	assert(writes == 1 && forwards == 1 && last_ns == 25000000);
	stm_heartbeat_unlink(&stm_heartbeat[0].data);
	assert(cancels == 1 && !stm_heartbeat[0].active);
	stm_heartbeat_exit();
	assert(registered_count == 0 && frees == 4 && unreg_calls == 4);
	reset();
	fail_alloc = 3;
	assert(stm_heartbeat_init() == -ENOMEM);
	assert(registered_count == 0 && frees == 2 && unreg_calls == 2);
	reset();
	fail_reg = 3;
	assert(stm_heartbeat_init() == -EIO);
	assert(registered_count == 0 && frees == 3 && unreg_calls == 2);
	reset();
	nr_devs = 32;
	assert(stm_heartbeat_init() == 0 && registered_count == 32);
	stm_heartbeat_exit();
	assert(registered_count == 0 && frees == 32);
	puts("stm_heartbeat: 7 host scenarios passed");
	return 0;
}
