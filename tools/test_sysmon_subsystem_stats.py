#!/usr/bin/env python3
"""Check the local Sysmon SMEM layouts and userspace ioctl numbers."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "drivers/sysmon_subsystem_stats"
header = (root / "include/linux/soc/qcom/sysmon_subsystem_stats.h").read_text()
ioctl = (root / "include/uapi/misc/sysmon_subsystem_stats_ioctl.h").read_text()
parts = ["""
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
#include <sys/ioctl.h>
typedef uint32_t u32;
typedef uint64_t u64;
"""]
for name in ("SYSMON_POWER_STATS_MAX_CLK_LEVELS",):
    parts.append(next(l for l in header.splitlines() if re.match(r"#define\s+" + name + r"\s", l)))
for name in ("sysmon_smem_power_stats", "sysmon_smem_q6_event_stats", "sleep_stats"):
    match = re.search(r"^struct " + name + r"\s*\{.*?^\};", header, re.M | re.S)
    if not match:
        raise ValueError(name)
    parts.append(match.group())
for name in ("HVX_UTILIZATION_QUERY", "HMX_UTILIZATION_QUERY", "Q6_CDSP_UTILIZATION"):
    parts.append(next(l for l in ioctl.splitlines() if re.match(r"#define\s+" + name + r"\s", l)))
parts.append("""
int main(void) {
 assert(SYSMON_POWER_STATS_MAX_CLK_LEVELS == 32);
 assert(sizeof(struct sysmon_smem_power_stats) == 400);
 assert(offsetof(struct sysmon_smem_power_stats, clk_arr) == 4);
 assert(offsetof(struct sysmon_smem_power_stats, active_time) == 132);
 assert(offsetof(struct sysmon_smem_power_stats, pc_time) == 260);
 assert(offsetof(struct sysmon_smem_power_stats, island_time) == 268);
 assert(offsetof(struct sysmon_smem_power_stats, current_clk) == 396);
 assert(sizeof(struct sysmon_smem_q6_event_stats) == 32);
 assert(sizeof(struct sleep_stats) == 32);
 assert(offsetof(struct sleep_stats, accumulated) == 24);
 assert(HVX_UTILIZATION_QUERY == 0x80047101UL);
 assert(HMX_UTILIZATION_QUERY == 0x80047102UL);
 assert(Q6_CDSP_UTILIZATION == 0x80047103UL);
 puts("PASS: 13 simulated Sysmon layout checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
