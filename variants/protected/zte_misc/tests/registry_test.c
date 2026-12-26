/* SPDX-License-Identifier: GPL-2.0-only */
/* Exercise the kernel registry implementation with a pthread SRCU model. */
#define _GNU_SOURCE
#include <assert.h>
#include <errno.h>
#include <pthread.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "../../../../drivers/zte_misc/zte_misc.h"
#include "../zte_misc_owned.h"

struct module { int live; int refs; };
struct kernel_param { const char *name; };
struct mock_srcu {
	pthread_mutex_t lock;
	pthread_cond_t changed;
	unsigned int readers;
};
#define DEFINE_MUTEX(name) pthread_mutex_t name = PTHREAD_MUTEX_INITIALIZER
#define DEFINE_STATIC_SRCU(name) \
	static struct mock_srcu name = { PTHREAD_MUTEX_INITIALIZER, PTHREAD_COND_INITIALIZER, 0 }
#define __rcu
#define GFP_KERNEL 0
#define ARRAY_SIZE(x) (sizeof(x) / sizeof((x)[0]))
#define mutex_lock(p) pthread_mutex_lock(p)
#define mutex_unlock(p) pthread_mutex_unlock(p)
#define rcu_access_pointer(p) __atomic_load_n(&(p), __ATOMIC_ACQUIRE)
#define rcu_dereference_protected(p, condition) rcu_access_pointer(p)
#define rcu_assign_pointer(p, v) __atomic_store_n(&(p), (v), __ATOMIC_RELEASE)
#define srcu_dereference(p, s) rcu_access_pointer(p)
#define WRITE_ONCE(p, v) __atomic_store_n(&(p), (v), __ATOMIC_RELEASE)
#define lockdep_is_held(p) 1
#define EXPORT_SYMBOL(x)
#define EXPORT_SYMBOL_GPL(x)
static int fail_alloc;
static void *kzalloc(size_t size, int flags)
{
	(void)flags;
	return fail_alloc ? NULL : calloc(1, size);
}
#define kfree(p) free(p)
static bool try_module_get(struct module *m)
{
	if (!__atomic_load_n(&m->live, __ATOMIC_ACQUIRE))
		return false;
	__atomic_add_fetch(&m->refs, 1, __ATOMIC_RELAXED);
	return true;
}
static void module_put(struct module *m)
{
	__atomic_sub_fetch(&m->refs, 1, __ATOMIC_RELAXED);
}
static int srcu_read_lock(struct mock_srcu *s)
{
	pthread_mutex_lock(&s->lock);
	s->readers++;
	pthread_mutex_unlock(&s->lock);
	return 0;
}
static void srcu_read_unlock(struct mock_srcu *s, int token)
{
	(void)token;
	pthread_mutex_lock(&s->lock);
	if (!--s->readers)
		pthread_cond_broadcast(&s->changed);
	pthread_mutex_unlock(&s->lock);
}
static void synchronize_srcu(struct mock_srcu *s)
{
	pthread_mutex_lock(&s->lock);
	while (s->readers)
		pthread_cond_wait(&s->changed, &s->lock);
	pthread_mutex_unlock(&s->lock);
}

static struct zte_misc_ops node_ops_list[] = {
	{ .node_name = "policy_enable" },
	{ .node_name = "demo_charging_policy" },
	{ .node_name = "zlog_enable_test" },
};
#define NODE_OPS_COUNT ARRAY_SIZE(node_ops_list)
#include "../zte_misc_registry.inc"

static struct module owner = { .live = 1 }, other = { .live = 1 };
static pthread_mutex_t gate_lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t gate = PTHREAD_COND_INITIALIZER;
static bool entered, proceed;
static int blocking_get(char *buf, const void *arg)
{
	pthread_mutex_lock(&gate_lock);
	entered = true;
	pthread_cond_broadcast(&gate);
	while (!proceed)
		pthread_cond_wait(&gate, &gate_lock);
	pthread_mutex_unlock(&gate_lock);
	return sprintf(buf, "%d", *(const int *)arg);
}
static int simple_get(char *buf, const void *arg)
{
	return sprintf(buf, "%d", *(const int *)arg);
}
static int simple_set(const char *value, const void *arg)
{
	return atoi(value) + *(const int *)arg;
}
static struct zte_misc_ops blocking = {
	.node_name = "policy_enable", .get = blocking_get,
};
static int argument = 42, read_result, unregister_result;
static bool unregister_done;

static void *reader(void *unused)
{
	(void)unused;
	read_result = zte_misc_get_node_val("policy_enable");
	return NULL;
}
static void *unregisterer(void *unused)
{
	(void)unused;
	unregister_result = zte_misc_unregister_owned(&blocking, &argument, &owner);
	__atomic_store_n(&unregister_done, true, __ATOMIC_RELEASE);
	return NULL;
}
static void wait_retiring(void)
{
	struct timespec delay = { .tv_nsec = 1000000 };
	int i;
	for (i = 0; i < 5000; i++) {
		if (__atomic_load_n(&zte_misc_retiring[0], __ATOMIC_ACQUIRE))
			return;
		nanosleep(&delay, NULL);
	}
	assert(!"timed out waiting for retirement");
}
#define THREADS 16
static pthread_barrier_t start;
static struct zte_misc_ops contenders[THREADS];
static int results[THREADS], values[THREADS];
static void *contend(void *arg)
{
	int i = (int)(intptr_t)arg;
	pthread_barrier_wait(&start);
	results[i] = zte_misc_register_owned(&contenders[i], &values[i], &owner);
	return NULL;
}

int main(void)
{
	pthread_t threads[THREADS], r, u;
	struct zte_misc_ops simple = {
		.node_name = "demo_charging_policy", .get = simple_get, .set = simple_set,
	};
	struct kernel_param param = { .name = "demo_charging_policy" };
	char buf[64] = { 0 };
	int i, winner = -1, count = 0;

	assert(zte_misc_register_owned(NULL, &argument, &owner) == -EINVAL);
	fail_alloc = 1;
	assert(zte_misc_register_owned(&simple, &argument, &owner) == -ENOMEM);
	fail_alloc = 0;
	assert(zte_misc_register_owned(&simple, &argument, &owner) == 0);
	assert(zte_misc_common_callback_get(buf, &param) == 2 && !strcmp(buf, "42"));
	assert(zte_misc_common_callback_set("3", &param) == 45);
	assert(zte_misc_unregister_owned(&simple, &argument, &other) == -EPERM);
	owner.live = 0;
	assert(zte_misc_get_node_val("demo_charging_policy") == -EINVAL);
	owner.live = 1;
	assert(zte_misc_unregister_owned(&simple, &argument, &owner) == 0);
	assert(zte_misc_get_node_val("demo_charging_policy") == -EINVAL);

	assert(!pthread_barrier_init(&start, NULL, THREADS));
	for (i = 0; i < THREADS; i++) {
		contenders[i] = simple;
		contenders[i].node_name = "policy_enable";
		values[i] = i + 1;
		assert(!pthread_create(&threads[i], NULL, contend, (void *)(intptr_t)i));
	}
	for (i = 0; i < THREADS; i++) {
		pthread_join(threads[i], NULL);
		if (!results[i]) { winner = i; count++; }
		else assert(results[i] == -EFAULT);
	}
	assert(count == 1);
	assert(zte_misc_get_node_val("policy_enable") == values[winner]);
	assert(!zte_misc_unregister_owned(&contenders[winner], &values[winner], &owner));
	pthread_barrier_destroy(&start);

	assert(!zte_misc_register_owned(&blocking, &argument, &owner));
	assert(!pthread_create(&r, NULL, reader, NULL));
	pthread_mutex_lock(&gate_lock);
	while (!entered)
		pthread_cond_wait(&gate, &gate_lock);
	pthread_mutex_unlock(&gate_lock);
	assert(owner.refs == 1);
	assert(!pthread_create(&u, NULL, unregisterer, NULL));
	wait_retiring();
	assert(!__atomic_load_n(&unregister_done, __ATOMIC_ACQUIRE));
	assert(zte_misc_register_owned(&contenders[winner], &values[winner], &owner) == -EBUSY);
	assert(zte_misc_get_node_val("policy_enable") == -EINVAL);
	pthread_mutex_lock(&gate_lock);
	proceed = true;
	pthread_cond_broadcast(&gate);
	pthread_mutex_unlock(&gate_lock);
	pthread_join(r, NULL);
	pthread_join(u, NULL);
	assert(read_result == 42 && unregister_result == 0 && owner.refs == 0);
	assert(!zte_misc_register_callback(&simple, &argument));
	assert(zte_misc_unregister_owned(&simple, &argument, &owner) == -EPERM);
	assert(zte_misc_get_node_val("demo_charging_policy") == 42);
	zte_misc_registry_shutdown();
	assert(zte_misc_get_node_val("demo_charging_policy") == -EINVAL);
	puts("PASS protected registry pthread model");
	return 0;
}
