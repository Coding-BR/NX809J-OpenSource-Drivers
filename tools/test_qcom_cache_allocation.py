#!/usr/bin/env python3
"""Exercise the reconstructed cache partition transaction with mocked MSC calls."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qcom_cache_allocation/qcom_cache_allocation.c").read_text()
match = re.search(r"^static int cache_allocation_configure\(.*?^\}", source, re.M | re.S)
if not match:
    raise ValueError("Missing cache_allocation_configure")

prefix = r"""
#include <assert.h>
#include <stdio.h>
#include <errno.h>
enum { APPS, GPU, SLC = 2 };
struct msc_query { int client; };
static struct msc_query msc_queries[] = {{APPS}, {GPU}};
struct cache_allocation { int client_input[2]; };
static int fail_at, calls, trace_count, clients[4], values[4];
static int msc_system_get_partition(unsigned id, void *query, void *value) {
 assert(id == SLC && ((struct msc_query *)query)->client == APPS);
 ++calls; if (fail_at == calls) return -EIO;
 *(int *)value = 7; return 0;
}
static int msc_system_set_partition(unsigned id, void *query, void *value) {
 assert(id == SLC && calls < 4);
 clients[calls] = ((struct msc_query *)query)->client;
 values[calls] = *(int *)value;
 ++calls; return fail_at == calls ? -EIO : 0;
}
#define pr_err(...) ((void)0)
static void trace_cache_alloc_config_update(int cpu, int gpu) {
 assert(cpu == 10 && gpu == 6); ++trace_count;
}
"""
suffix = r"""
int main(void) {
 struct cache_allocation p = {{10, 6}};
 for (int scenario = 0; scenario <= 3; ++scenario) {
  fail_at = scenario; calls = trace_count = 0;
  int ret = cache_allocation_configure(&p);
  if (!scenario) {
   assert(ret == 0 && calls == 3 && trace_count == 1);
   assert(clients[1] == APPS && values[1] == 10);
   assert(clients[2] == GPU && values[2] == 6);
  } else {
   assert(ret == -EIO && trace_count == 0);
   assert(calls == (scenario == 3 ? 4 : scenario));
   if (scenario == 3) assert(clients[3] == APPS && values[3] == 7);
  }
 }
 puts("PASS: 4 simulated cache allocation transactions"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text(prefix + match.group() + suffix)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
