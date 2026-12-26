// SPDX-License-Identifier: GPL-2.0-only
#define ZLOG_EXCEPTION_HOST_TEST
#define ZLOG_EXCEPTION_THREAD_TEST

int zlog_test_alloc_call;
int zlog_test_alloc_fail_at;
int zlog_test_copy_from_fail;
int zlog_test_copy_to_fail;
int zlog_test_wait_result;
int zlog_test_misc_register_result;
int zlog_test_misc_deregister_calls;

#include "../zlog_exception.c"
#include <sched.h>

#define PRODUCERS 4
#define CONSUMERS 4
#define PER_PRODUCER 10000
#define TOTAL (PRODUCERS * PER_PRODUCER)

static unsigned int seen[TOTAL];
static unsigned int tickets;
static unsigned int failures;

static void *producer(void *argument)
{
	size_t index = (size_t)argument;
	struct file file = { .f_mode = FMODE_READ };
	loff_t position = 0;
	unsigned int i;

	for (i = 0; i < PER_PRODUCER; i++) {
		uint32_t value = index * PER_PRODUCER + i;
		ssize_t result;
		do {
			if (i & 1)
				result = zlog_write_internal((const char *)&value, sizeof(value));
			else
				result = zlog_write(&file, (const char *)&value,
						    sizeof(value), &position);
			if (result == -ENOMEM)
				sched_yield();
		} while (result == -ENOMEM);
		if (result != sizeof(value))
			__atomic_add_fetch(&failures, 1, __ATOMIC_RELAXED);
	}
	return NULL;
}

static void *consumer(void *argument)
{
	struct file file = { .f_mode = FMODE_READ };
	loff_t position = 0;
	unsigned int ticket;
	(void)argument;

	for (;;) {
		char data[sizeof(uint32_t) + 1];
		uint32_t value;
		ssize_t length;
		ticket = __atomic_fetch_add(&tickets, 1, __ATOMIC_RELAXED);
		if (ticket >= TOTAL)
			break;
		length = zlog_read(&file, data, sizeof(data), &position);
		if (length != sizeof(data) || data[sizeof(uint32_t)] != 0) {
			__atomic_add_fetch(&failures, 1, __ATOMIC_RELAXED);
			continue;
		}
		memcpy(&value, data, sizeof(value));
		if (value >= TOTAL)
			__atomic_add_fetch(&failures, 1, __ATOMIC_RELAXED);
		else if (__atomic_add_fetch(&seen[value], 1, __ATOMIC_RELAXED) != 1)
			__atomic_add_fetch(&failures, 1, __ATOMIC_RELAXED);
	}
	return NULL;
}

int main(void)
{
	pthread_t writers[PRODUCERS], readers[CONSUMERS];
	unsigned int i;

	if (zlog_init())
		return 1;
	for (i = 0; i < CONSUMERS; i++)
		if (pthread_create(&readers[i], NULL, consumer, NULL))
			return 1;
	for (i = 0; i < PRODUCERS; i++)
		if (pthread_create(&writers[i], NULL, producer, (void *)(size_t)i))
			return 1;
	for (i = 0; i < PRODUCERS; i++)
		pthread_join(writers[i], NULL);
	for (i = 0; i < CONSUMERS; i++)
		pthread_join(readers[i], NULL);
	for (i = 0; i < TOTAL; i++)
		if (seen[i] != 1)
			failures++;
	if (g_zlog_info.fragment_count || !list_empty(&g_zlog_info.fragments))
		failures++;
	zlog_exit();
	pthread_mutex_destroy(&g_zlog_info.list_mutex.value);
	pthread_mutex_destroy(&g_zlog_info.poll_wq.lock);
	pthread_cond_destroy(&g_zlog_info.poll_wq.cond);
	if (failures) {
		fprintf(stderr, "FAIL threaded queue: %u errors\n", failures);
		return 1;
	}
	printf("PASS threaded queue: %u messages, %u producers, %u consumers\n",
	       TOTAL, PRODUCERS, CONSUMERS);
	return 0;
}
