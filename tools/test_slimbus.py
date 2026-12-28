#!/usr/bin/env python3
"""Run the original SLIMbus clock-pause sequence with simulated providers."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/slimbus/sched.c").read_text()
start = source.index("int slim_ctrl_clk_pause(")
body = source.index("{", start)
depth = 0
for pos in range(body, len(source)):
    depth += (source[pos] == "{") - (source[pos] == "}")
    if depth == 0:
        function = source[start:pos + 1]
        break
else:
    raise ValueError("Unterminated function")

preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
typedef unsigned char u8;
enum { SLIM_CLK_ACTIVE, SLIM_CLK_ENTERING_PAUSE, SLIM_CLK_PAUSED, SLIM_CLK_UNSPECIFIED };
enum { SLIM_MSG_MC_BEGIN_RECONFIGURATION = 1, SLIM_MSG_MC_NEXT_PAUSE_CLOCK,
       SLIM_MSG_MC_RECONFIGURE_NOW, SLIM_LA_MANAGER };
#define SLIM_MAX_TIDS 256
#define msecs_to_jiffies(x) (x)
#define pr_err(...) ((void)0)
struct mutex { int held; };
struct completion { int done; };
struct slim_sched { int clk_state; struct completion pause_comp; struct mutex m_reconf; };
struct slim_val_inf { int num_bytes; void *wbuf; void *rbuf; void *unused; };
struct slim_msg_txn { int mc, rl; struct slim_val_inf *msg; };
struct slim_controller {
    struct slim_sched sched; int txn_lock, tid_idr;
    int (*wakeup)(struct slim_controller *);
};
#define DEFINE_SLIM_BCAST_TXN(n, code, len, la, m) struct slim_msg_txn n = { code, len, m }
static int pending, timeout, fail_transfer, transfers, wake_result, wake_count, completed;
static int codes[3], lengths[3], values[3];
static void mutex_lock(struct mutex *m) { assert(!m->held); m->held = 1; }
static void mutex_unlock(struct mutex *m) { assert(m->held); m->held = 0; }
#define spin_lock_irqsave(l, f) ((void)(l), (f) = 0)
#define spin_unlock_irqrestore(l, f) ((void)(l), (void)(f))
static void *idr_find(int *idr, int i) { return pending && i == 3 ? idr : NULL; }
static unsigned long wait_for_completion_timeout(struct completion *c, int ms) {
    assert(ms == 100); return timeout ? 0 : 1;
}
static void complete(struct completion *c) { c->done++; completed++; }
static int slim_do_transfer(struct slim_controller *c, struct slim_msg_txn *t) {
    int i = transfers++; assert(i < 3);
    codes[i] = t->mc; lengths[i] = t->rl; values[i] = t->msg->wbuf ? *(u8 *)t->msg->wbuf : -1;
    return fail_transfer == i + 1 ? -EIO : 0;
}
static int wake(struct slim_controller *c) { wake_count++; return wake_result; }
static void reset(struct slim_controller *c) {
    memset(c, 0, sizeof(*c)); c->wakeup = wake;
    pending = timeout = fail_transfer = transfers = wake_result = wake_count = completed = 0;
}
"""
main = r"""
int main(void) {
    struct slim_controller c;
    reset(&c); assert(slim_ctrl_clk_pause(&c, false, SLIM_CLK_UNSPECIFIED + 1) == -EINVAL && !c.sched.m_reconf.held);
    reset(&c); assert(!slim_ctrl_clk_pause(&c, true, 0) && !wake_count && !transfers);
    reset(&c); c.sched.clk_state = SLIM_CLK_PAUSED; timeout = 1;
    assert(slim_ctrl_clk_pause(&c, true, 0) == -ETIMEDOUT && !wake_count && c.sched.clk_state == SLIM_CLK_PAUSED);
    reset(&c); c.sched.clk_state = SLIM_CLK_PAUSED; wake_result = -EIO;
    assert(slim_ctrl_clk_pause(&c, true, 0) == -EIO && wake_count == 1 && c.sched.clk_state == SLIM_CLK_PAUSED);
    reset(&c); c.sched.clk_state = SLIM_CLK_PAUSED;
    assert(!slim_ctrl_clk_pause(&c, true, 0) && wake_count == 1 && c.sched.clk_state == SLIM_CLK_ACTIVE);
    reset(&c); c.sched.clk_state = SLIM_CLK_PAUSED;
    assert(!slim_ctrl_clk_pause(&c, false, 0) && !transfers);
    reset(&c); pending = 1;
    assert(slim_ctrl_clk_pause(&c, false, 0) == -EBUSY && !transfers && c.sched.clk_state == SLIM_CLK_ACTIVE);
    reset(&c); fail_transfer = 2;
    assert(slim_ctrl_clk_pause(&c, false, 0) == -EIO && transfers == 2 && !completed && c.sched.clk_state == SLIM_CLK_ACTIVE);
    reset(&c);
    assert(!slim_ctrl_clk_pause(&c, false, 1) && transfers == 3 && completed == 1 && c.sched.clk_state == SLIM_CLK_PAUSED);
    assert(codes[0] == SLIM_MSG_MC_BEGIN_RECONFIGURATION && codes[1] == SLIM_MSG_MC_NEXT_PAUSE_CLOCK &&
           codes[2] == SLIM_MSG_MC_RECONFIGURE_NOW && lengths[0] == 3 && lengths[1] == 4 && lengths[2] == 3 && values[1] == 1);
    puts("PASS: 10 simulated SLIMbus clock pause checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + function + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
