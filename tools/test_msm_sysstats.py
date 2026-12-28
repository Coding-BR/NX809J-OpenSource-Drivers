#!/usr/bin/env python3
"""Check the original system heap classification and KGSL callback routing."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/msm-sysstats/msm_sysstats.c").read_text()

def extract(name):
    m = re.search(r"^(?:static )?(?:u64|void|bool) " + name + r"\([^;{}]*\)\s*\{", source, re.M)
    if not m:
        raise ValueError(name)
    start = m.end() - 1
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if not depth:
            return source[m.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/types.h>
typedef uint64_t u64;
struct dma_buf { const char *exp_name; };
static u64 (*sysstats_kgsl_get_stats)(pid_t);
static int checks;
static u64 callback(pid_t pid) { return (u64)pid + 10; }
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    const char *names[] = {"qcom,system", "qcom,system-uncached", "system-secure",
        "qcom,secure-pixel", "qcom,secure-non-pixel"};
    struct dma_buf buf;
    for (unsigned int i = 0; i < sizeof(names)/sizeof(names[0]); i++) {
        buf.exp_name = names[i]; CHECK(is_system_dmabufheap(&buf));
    }
    buf.exp_name = "other"; CHECK(!is_system_dmabufheap(&buf));
    buf.exp_name = "qcom,system-extra"; CHECK(!is_system_dmabufheap(&buf));
    sysstats_register_kgsl_stats_cb(callback);
    CHECK(sysstats_kgsl_get_stats(3) == 13);
    sysstats_unregister_kgsl_stats_cb();
    CHECK(sysstats_kgsl_get_stats(3) == 0);
    printf("PASS: %d simulated system statistics checks\n", checks);
    return 0;
}
"""
names = ["sysstats_kgsl_stats", "sysstats_register_kgsl_stats_cb",
         "sysstats_unregister_kgsl_stats_cb", "is_system_dmabufheap"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-Wno-unused-parameter",
                    "-fsanitize=undefined", "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
