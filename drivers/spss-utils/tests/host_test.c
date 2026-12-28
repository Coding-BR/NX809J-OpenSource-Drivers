#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#define __packed __attribute__((packed))
#include "../include/linux/spss_utils.h"
#define pr_err(...) ((void)0)
#define pr_debug(...) ((void)0)
#define ERESTARTSYS 512
struct completion { int signaled; };
static struct completion spss_events[SPSS_NUM_EVENTS];
static bool spss_events_signaled[SPSS_NUM_EVENTS];
static int event_lock, lock_held, wait_result;
static unsigned long last_timeout;
static void mutex_lock(int *lock) { (void)lock; assert(!lock_held); lock_held=1; }
static void mutex_unlock(int *lock) { (void)lock; assert(lock_held); lock_held=0; }
static void complete_all(struct completion *c) { c->signaled=1; }
static unsigned long msecs_to_jiffies(unsigned long ms) { return ms; }
static long wait_for_completion_interruptible_timeout(struct completion *c, unsigned long ticks) {
 last_timeout=ticks; return c->signaled ? 1 : wait_result;
}
static int wait_for_completion_interruptible(struct completion *c) {
 return c->signaled ? 0 : wait_result;
}
#include "functions.inc"
static unsigned checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
int main(void) {
 struct spss_ioc_wait_for_event wait={0,2,0};
 struct spss_ioc_signal_event signal={0,0};
 struct spss_ioc_is_signaled query={0,0};
 CHECK(spss_is_event_signaled(&query)==0 && query.status==EVENT_STATUS_NOT_SIGNALED);
 wait_result=0;
 CHECK(spss_wait_for_event(&wait)==0 && wait.status==EVENT_STATUS_TIMEOUT && last_timeout==2000);
 wait_result=-ERESTARTSYS;
 CHECK(spss_wait_for_event(&wait)==-ERESTARTSYS && wait.status==EVENT_STATUS_ABORTED);
 wait.timeout_sec=0;
 CHECK(spss_wait_for_event(&wait)==-ERESTARTSYS && wait.status==EVENT_STATUS_ABORTED);
 CHECK(spss_signal_event(&signal)==0 && signal.status==EVENT_STATUS_SIGNALED);
 CHECK(spss_signal_event(&signal)==-EINVAL);
 CHECK(spss_is_event_signaled(&query)==0 && query.status==EVENT_STATUS_SIGNALED);
 CHECK(spss_wait_for_event(&wait)==0 && wait.status==EVENT_STATUS_SIGNALED);
 wait.timeout_sec=1;
 CHECK(spss_wait_for_event(&wait)==0 && wait.status==EVENT_STATUS_SIGNALED);
 wait.event_id=SPSS_NUM_EVENTS; signal.event_id=SPSS_NUM_EVENTS; query.event_id=SPSS_NUM_EVENTS;
 CHECK(spss_wait_for_event(&wait)==-EINVAL);
 CHECK(spss_signal_event(&signal)==-EINVAL);
 CHECK(spss_is_event_signaled(&query)==-EINVAL && !lock_held);
 printf("PASS: %u simulated SPSS event checks\n", checks);
 return 0;
}
