#!/usr/bin/env python3
"""Test the source driver's copies of decoded LPM statistics on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qcom_lpm_monitor/core/qcom_lpm_monitor.c").read_text()
def extract(name):
    m = re.search(r"^static void " + name + r"\(.*?^\}", source, re.M | re.S)
    if not m:
        raise ValueError(name)
    return m.group(0)

prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;
typedef uint64_t u64;
#define QLPMM_MAX_NAME_LEN 41
struct qlpmm_sslv_clock { u32 count; u64 last_on_ts, last_off_ts; char clock_name[41]; };
struct qlpmm_ss_clks_info { u32 lpm_resource_count, num_clk_enabled; char resource_name[41]; struct qlpmm_sslv_clock data[40]; };
struct qlpmm_ss_info { struct { u32 lpm_resource_count, num_clk_enabled; char resource_name[41]; struct qlpmm_sslv_clock data[40]; } ci; };
struct string { char qmi_string[41]; };
struct clock { u32 count; u64 last_on_timestamp, last_off_timestamp; struct string clock_name; };
struct resource { struct string resource_name; u32 num_clk_enabled; struct clock data[40]; };
struct lpm_monitor_report_to_apps_req_msg_v01 { u32 lpm_resource_count; struct resource data[1]; };
"""
suffix = r"""
int main(void)
{
    struct lpm_monitor_report_to_apps_req_msg_v01 req = {.lpm_resource_count=3, .data={{{"adsp"}, 2, {{7,11,13,{"clock-a"}},{8,17,19,{"clock-b"}}}}}};
    struct qlpmm_ss_info si = {0};
    struct qlpmm_ss_clks_info out = {0};
    qlpmm_ss_req_data_ops(&si, &req);
    qlpmm_ss_data_ops(&out, &si);
    assert(out.lpm_resource_count == 3 && out.num_clk_enabled == 2);
    assert(!strcmp(out.resource_name, "adsp"));
    assert(!strcmp(out.data[0].clock_name, "clock-a") && out.data[0].count == 7);
    assert(out.data[0].last_on_ts == 11 && out.data[0].last_off_ts == 13);
    assert(!strcmp(out.data[1].clock_name, "clock-b") && out.data[1].count == 8);
    assert(out.data[1].last_on_ts == 17 && out.data[1].last_off_ts == 19);
    puts("PASS: 6 simulated LPM statistics copy checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, extract("qlpmm_ss_req_data_ops"), extract("qlpmm_ss_data_ops"), suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-Wno-format-security", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
