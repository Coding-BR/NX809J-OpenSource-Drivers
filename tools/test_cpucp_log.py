#!/usr/bin/env python3
"""Exercise the CPUCP log level SCMI operations with host mocks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/cpucp_log/cpucp_log.c").read_text()
functions = []
for name in ("set_log_level", "get_log_level"):
    match = re.search(r"^static int " + name + r"\(.*?^\}", source, re.M | re.S)
    if not match:
        raise ValueError(name)
    functions.append(match.group())
prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint64_t u64;
#define CPUCP_CTRL_ALGO_STR 123
#define LOGBUF_IDX 1
#define pr_err(...) ((void)0)
static void *ph;
static int failure;
static u64 saved;
static int get_param(void *p, void *v, u64 algo, int idx, int off, int len) {
 (void)p; assert(algo == 123 && idx == 1 && off == 0 && len == sizeof(u64));
 if (failure) return -5; *(u64 *)v = saved; return 0;
}
static int set_param(void *p, void *v, u64 algo, int idx, int len) {
 (void)p; assert(algo == 123 && idx == 1 && len == sizeof(u64));
 if (failure) return -5; saved = *(u64 *)v; return 0;
}
static struct { int (*get_param)(void *,void *,u64,int,int,int);
 int (*set_param)(void *,void *,u64,int,int); } operations = {get_param,set_param}, *ops = &operations;
"""
suffix = r"""
int main(void) {
 u64 level = 0;
 assert(set_log_level(NULL, 4) == 0 && saved == 4);
 assert(get_log_level(NULL, &level) == 0 && level == 4);
 failure = 1;
 assert(set_log_level(NULL, 9) == -5 && saved == 4);
 assert(get_log_level(NULL, &level) == -5 && level == 4);
 puts("PASS: 4 simulated CPUCP log level checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *functions, suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-Wno-unused-parameter",
                    "-Wno-misleading-indentation", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
