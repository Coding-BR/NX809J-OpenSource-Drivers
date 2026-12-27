/* SPDX-License-Identifier: GPL-2.0 */
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <errno.h>
typedef uint32_t u32;
struct mutex { int held; };
struct timer_list { unsigned long expires; };
struct hrtimer { int unused; };
struct led_pattern { u32 delta_t; int brightness; };
struct led_classdev {
	void *trigger_data;
	u32 max_brightness, brightness;
	int (*pattern_set)(struct led_classdev *, struct led_pattern *, u32, int);
	int (*pattern_clear)(struct led_classdev *);
};
static unsigned long jiffies, last_interval;
static int starts, cancels, updates, clears, hw_result;
#define MAX_PATTERNS 1024
#define UPDATE_INTERVAL 50
#define HRTIMER_MODE_REL 0
static long ns_to_ktime(long x) { return x; }
static long ms_to_ktime(long x) { return x; }
static unsigned long msecs_to_jiffies(unsigned long x) { return x; }
static void hrtimer_start(struct hrtimer *t, long n, int m)
{ (void)t; (void)n; (void)m; starts++; }
static void hrtimer_cancel(struct hrtimer *t) { (void)t; cancels++; }
static void hrtimer_forward_now(struct hrtimer *t, long n)
{ (void)t; last_interval = n; }
static void add_timer(struct timer_list *t) { (void)t; starts++; }
static void del_timer_sync(struct timer_list *t) { (void)t; cancels++; }
static void mod_timer(struct timer_list *t, unsigned long n)
{ (void)t; last_interval = n - jiffies; }
static void mutex_lock(struct mutex *m) { assert(!m->held); m->held = 1; }
static void mutex_unlock(struct mutex *m) { assert(m->held); m->held = 0; }
static void led_set_brightness(struct led_classdev *c, u32 b)
{ c->brightness = b; updates++; }
#include "under_test.inc"
static int hw_set(struct led_classdev *c, struct led_pattern *p, u32 n, int repeat)
{ (void)c; (void)p; assert(n == 2 && repeat == 3); return hw_result; }
static int hw_clear(struct led_classdev *c) { (void)c; clears++; return 0; }
int main(void)
{
	struct led_classdev led = {.max_brightness = 100};
	struct pattern_trig_data data = {.led_cdev = &led, .is_indefinite = true, .last_repeat = -1};
	const u32 tuples[] = {0, 100, 100, 100};
	int tests = 0;
	led.trigger_data = &data;
	assert(pattern_trig_store_patterns(&led, "0 100 100 100\n", NULL, 14, PATTERN_TYPE_SW) == 14);
	assert(data.npatterns == 2 && starts == 1 && cancels == 1); tests++;
	assert(pattern_trig_compute_brightness(&data) == 0);
	data.delta_t = 50;
	assert(pattern_trig_compute_brightness(&data) == 50); tests++;
	pattern_trig_timer_common_function(&data);
	assert(led.brightness == 50 && last_interval == 50 && data.delta_t == 100); tests++;
	data.delta_t = 150;
	pattern_trig_timer_common_function(&data);
	assert(data.curr == &data.patterns[1] && led.brightness == 100); tests++;
	data.is_indefinite = false; data.repeat = 1;
	data.curr = data.patterns + 1; data.next = data.patterns; data.delta_t = 150;
	int before = updates;
	pattern_trig_timer_common_function(&data);
	assert(data.repeat == 0 && updates == before); tests++;
	assert(pattern_trig_store_patterns(&led, "101 1\n", NULL, 6, PATTERN_TYPE_SW) == -EINVAL);
	assert(data.npatterns == 0); tests++;
	assert(pattern_trig_store_patterns(&led, "bad\n", NULL, 4, PATTERN_TYPE_SW) == -EINVAL); tests++;
	assert(pattern_trig_store_patterns(&led, "1 20\n", NULL, 5, PATTERN_TYPE_SW) == -EINVAL);
	assert(data.npatterns == 0); tests++;
	data.is_indefinite = true;
	assert(pattern_trig_store_patterns(&led, NULL, tuples, 4, PATTERN_TYPE_HR) == 4);
	assert(data.type == PATTERN_TYPE_HR && data.npatterns == 2); tests++;
	led.pattern_set = hw_set; led.pattern_clear = hw_clear; data.repeat = 3;
	assert(pattern_trig_store_patterns(&led, NULL, tuples, 4, PATTERN_TYPE_HW) == 4); tests++;
	hw_result = -EIO;
	assert(pattern_trig_store_patterns(&led, NULL, tuples, 4, PATTERN_TYPE_HW) == -EIO);
	assert(data.npatterns == 0 && clears == 1); tests++;
	printf("ledtrig_pattern: %d host scenarios passed\n", tests);
	return 0;
}
