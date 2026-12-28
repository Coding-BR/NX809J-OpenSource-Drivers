#!/usr/bin/env python3
"""Check the local Qualcomm statistics layouts and ioctl encoding."""
from pathlib import Path
import re
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] / "drivers/qcom_stats/qcom_stats.c").read_text()
parts = ["""
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
#include <sys/ioctl.h>
typedef uint32_t u32;
typedef uint64_t u64;
"""]
for name in ("MAX_ISLAND_STATS_NAME_LENGTH", "SUBSYSTEM_STATS_MAGIC_NUM"):
    parts.append(next(l for l in source.splitlines() if re.match(r"#define\s+" + name + r"\s", l)))
for name in ("sleep_stats", "appended_stats", "island_stats"):
    match = re.search(r"^struct " + name + r"\s*\{.*?^\};", source, re.M | re.S)
    if not match:
        raise ValueError(name)
    parts.append(match.group())
parts.append("""
#define STATS_TEST_IOCTL(n) _IOR(SUBSYSTEM_STATS_MAGIC_NUM, n, struct sleep_stats *)
int main(void) {
 assert(sizeof(void *) == 8);
 assert(sizeof(struct sleep_stats) == 32);
 assert(offsetof(struct sleep_stats, count) == 4);
 assert(offsetof(struct sleep_stats, last_entered_at) == 8);
 assert(offsetof(struct sleep_stats, accumulated) == 24);
 assert(sizeof(struct appended_stats) == 16);
 assert(MAX_ISLAND_STATS_NAME_LENGTH == 16);
 assert(sizeof(struct island_stats) == 72);
 assert(offsetof(struct island_stats, last_entered_at) == 24);
 assert(offsetof(struct island_stats, vid) == 48);
 assert(STATS_TEST_IOCTL(0) == 0x80089d00UL);
 assert(STATS_TEST_IOCTL(15) == 0x80089d0fUL);
 puts("PASS: 12 simulated Qualcomm stats layout checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
