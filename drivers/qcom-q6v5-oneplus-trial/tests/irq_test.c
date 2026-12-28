/* SPDX-License-Identifier: GPL-2.0 */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef unsigned char u8;
typedef int irqreturn_t;
#define IRQ_HANDLED 1
#define noinline __attribute__((noinline))
#define EXPORT_SYMBOL(x)
#define IS_ENABLED(x) 0
#define QCOM_SMEM_HOST_ANY (-1)
#define IS_ERR(p) ((uintptr_t)(p) >= (uintptr_t)-4095)
#define RPROC_WATCHDOG 1
#define RPROC_FATAL_ERROR 2
struct rproc { const char *name; int recovery_disabled; };
struct completion { int done; };
struct qcom_q6v5 {
	void *dev;
	struct rproc *rproc;
	int early_boot, running, crash_reason, crash_stack, smem_host_id;
	unsigned long seq, crash_seq;
	struct completion subsys_booted, stop_done;
	int crash_handler;
	void *ssr_subdev, *ws;
};
struct zlog_client { int unused; };
static struct zlog_client client;
static struct zlog_client *zlog_q6v5_client;
static void *system_unbound_wq;
static const char *reason, *stack_reason;
static char events[128];
static unsigned int count;
static void event(char e) { assert(count + 1 < sizeof(events)); events[count++] = e; events[count] = 0; }
static int completion_done(struct completion *c) { return c->done; }
static void complete(struct completion *c) { c->done = 1; event('C'); }
static unsigned long long get_cycles(void) { return 1; }
static void log_message(const char *fmt, ...) { (void)fmt; }
#define dev_err(dev, ...) log_message(__VA_ARGS__)
#define dev_info(dev, ...) log_message(__VA_ARGS__)
static char *qcom_smem_get(int host, int id, size_t *len)
{
	const char *s;
	(void)host;
	event(id == 1 ? 'R' : 'S');
	s = id == 1 ? reason : stack_reason;
	*len = s ? strlen(s) : 0;
	return s ? (char *)s : (char *)(uintptr_t)-1;
}
static void qcom_q6v5_conditional_recovery(struct qcom_q6v5 *q, const char *s)
{ (void)q; (void)s; event('D'); }
static void zlog_client_record(struct zlog_client *c, const char *fmt, ...)
{ assert(c); (void)fmt; event('Z'); }
static void zlog_client_notify(struct zlog_client *c, int n)
{ assert(c && n == 0x100); event('N'); }
static void qcom_notify_early_ssr_clients(void *s) { assert(s); event('E'); }
static void queue_work(void *wq, int *work) { (void)wq; assert(work); event('Q'); }
static void __pm_stay_awake(void *ws) { (void)ws; event('A'); }
static void rproc_report_crash(struct rproc *r, int type) { assert(r); event(type == 1 ? 'W' : 'F'); }
#define trace_rproc_qcom_event(dev, type, msg) event('T')

#include "extracted.h"

static void reset(void) { count = 0; events[0] = 0; }
static void expect(const char *s) { assert(strcmp(events, s) == 0); }
int main(void)
{
	struct rproc r = {"remoteproc-mss", 0};
	struct qcom_q6v5 q = {.rproc = &r, .running = 1, .crash_reason = 1,
		.crash_stack = 2, .smem_host_id = 0, .seq = 9,
		.ssr_subdev = &r, .ws = &r, .early_boot = 1};
	reason = "fault"; stack_reason = "stack"; zlog_q6v5_client = &client;
	reset(); assert(q6v5_wdog_interrupt(0, &q) == IRQ_HANDLED);
	expect("CRDZNSEAWT"); assert(!q.running && q.crash_seq == 9);
	assert(get_ss_panic_buf_byte() == 'M');
	reset(); assert(q6v5_wdog_interrupt(0, &q) == IRQ_HANDLED); expect("C");
	reset(); assert(q6v5_fatal_interrupt(0, &q) == IRQ_HANDLED); expect("");
	q.running = 1; r.recovery_disabled = 1; r.name = "remoteproc-adsp";
	reset(); assert(q6v5_fatal_interrupt(0, &q) == IRQ_HANDLED);
	expect("RDSEQT"); assert(get_ss_panic_buf_byte() == 'A');
	q.running = 1; r.recovery_disabled = 0; r.name = "remoteproc-mss";
	zlog_q6v5_client = 0; reason = "fault"; q.crash_stack = 0;
	reset(); q6v5_fatal_interrupt(0, &q); expect("RDEAFT");
	q.running = 1; reason = 0; q.ssr_subdev = 0; r.recovery_disabled = 1;
	reset(); q6v5_wdog_interrupt(0, &q); expect("RQT");
	printf("PASS: 6 simulated Q6V5 interrupt scenarios\n");
	return 0;
}
