#!/usr/bin/env python3
"""Check original bandwidth conversions and vote mapping with host stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/bwmon/bwmon.c").read_text()

def extract(name):
    m = re.search(r"^static (?:unsigned long|unsigned int|u32) " + name +
                  r"\([^;{}]*\)\s*\{", source, re.M)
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
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
typedef uint8_t u8;
#define USEC_PER_SEC 1000000UL
#define MSEC_PER_SEC 1000UL
#define SZ_1M 1048576UL
#define MB_SHIFT 20
#define DIV_ROUND_UP(n, d) (((n) + (d) - 1) / (d))
#define DIV_ROUND_UP_ULL(n, d) DIV_ROUND_UP(n, d)
#define do_div(n, d) ((n) /= (d))
struct bwmon_second_map { u32 src_freq, dst_freq; };
struct bw_hwmon { struct bwmon_second_map *second_map; };
static int checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    struct bwmon_second_map map[] = {{100, 10}, {200, 20}, {300, 30}, {0, 0}};
    struct bw_hwmon hw = {map};
    CHECK(bytes_to_mbps(1048576, 1000000) == 1);
    CHECK(bytes_to_mbps(1048577, 1000000) == 2);
    CHECK(bytes_to_mbps(0, 1000) == 0);
    CHECK(mbps_to_bytes(1, 1000) == 1048576);
    CHECK(mbps_to_bytes(1, 1) == 1048576);
    CHECK(mbps_to_bytes(0, 1000) == 0);
    CHECK(mbps_to_count(100, 1000, 20) == 100);
    CHECK(mbps_to_count(100, 1000, 21) == 50);
    CHECK(mbps_to_count(100, 1000, 19) == 200);
    CHECK(get_dst_from_map(&hw, 99) == 10);
    CHECK(get_dst_from_map(&hw, 150) == 20);
    CHECK(get_dst_from_map(&hw, 301) == 30);
    hw.second_map = NULL; CHECK(get_dst_from_map(&hw, 100) == 0);
    printf("PASS: %d simulated bandwidth conversion and mapping checks\n", checks);
    return 0;
}
"""
names = ["bytes_to_mbps", "mbps_to_bytes", "mbps_to_count", "get_dst_from_map"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
