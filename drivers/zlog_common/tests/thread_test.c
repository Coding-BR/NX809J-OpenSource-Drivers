// SPDX-License-Identifier: GPL-2.0-only
#define ZLOG_COMMON_HOST_TEST
#define ZLOG_COMMON_THREAD_TEST
#include "host_stubs.h"

struct timezone sys_tz;
int host_fail_alloc, host_fail_copy, host_fail_misc, host_fail_vsnprintf;
int host_fail_workqueue, host_destroy_workqueue_calls;
int host_cancel_calls, host_queue_calls, host_queue_cpu, host_misc_calls;
int host_kfree_calls;
unsigned long host_queue_delay;

ssize_t zlog_write_internal(const char *buffer, size_t count)
{
	(void)buffer;
	return count;
}

#include "../zlog_common.c"

#define THREADS 8
#define ITERATIONS 2000

static pthread_barrier_t start;
static pthread_mutex_t active_lock = PTHREAD_MUTEX_INITIALIZER;
static struct zlog_client *active[THREADS];
static unsigned int failures;

static void fail(void)
{
	__atomic_add_fetch(&failures, 1, __ATOMIC_RELAXED);
}

static void *run_worker(void *argument)
{
	size_t index = (size_t)argument;
	char name[32];
	struct zlog_mod_info module = { .module_no = (u32)index + 1 };
	unsigned int i, j;

	snprintf(name, sizeof(name), "worker-%zu", index);
	module.client_name = name;
	pthread_barrier_wait(&start);
	for (i = 0; i < ITERATIONS; i++) {
		struct zlog_client *client = zlog_register_client(&module);
		if (!client) {
			fail();
			continue;
		}
		pthread_mutex_lock(&active_lock);
		for (j = 0; j < THREADS; j++)
			if (active[j] == client)
				fail();
		active[index] = client;
		pthread_mutex_unlock(&active_lock);
		if (zlog_register_client(&module) != client ||
		    zlog_client_record(client, "iteration=%u", i) <= 0)
			fail();
		pthread_mutex_lock(&active_lock);
		active[index] = NULL;
		pthread_mutex_unlock(&active_lock);
		zlog_unregister_client(client);
	}
	return NULL;
}

int main(void)
{
	pthread_t threads[THREADS];
	unsigned int i;

	if (zlog_common_init() || pthread_barrier_init(&start, NULL, THREADS))
		return 1;
	for (i = 0; i < THREADS; i++)
		if (pthread_create(&threads[i], NULL, run_worker, (void *)(size_t)i))
			return 1;
	for (i = 0; i < THREADS; i++)
		pthread_join(threads[i], NULL);
	for (i = 0; i < ZLOG_CLIENT_MAX; i++)
		if (g_zlog_server.client_list[i].registered ||
		    g_zlog_server.client_list[i].record_buffer)
			fail();
	free((void *)g_zlog_server.miscdev.name);
	pthread_barrier_destroy(&start);
	if (failures) {
		fprintf(stderr, "FAIL %u registry errors\n", failures);
		return 1;
	}
	printf("PASS %u threads, %u registration cycles\n",
	       THREADS, THREADS * ITERATIONS);
	return 0;
}
