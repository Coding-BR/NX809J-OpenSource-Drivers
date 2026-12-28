#!/usr/bin/env python3
"""Exercise the actual battery thermistor tables and conversion functions on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qti_btl/qti_btl.c").read_text()
def extract(pattern):
    match = re.search(pattern, source, re.M | re.S)
    if not match:
        raise ValueError(pattern)
    return match.group(0)

tables = [extract(r"^static const struct vadc_map_pt adc_gen4_batt_therm_" + n + r"_map\[\] = \{.*?^\};")
          for n in ("100k", "10k")]
functions = [extract(r"^static (?:int|u64) " + n + r"\(.*?^\}")
             for n in ("adc_to_temp_map", "temp_to_adc_map", "validate_thresholds")]
defines = [extract(r"^[ \t]*#define " + n + r"\s+[^\n]+")
           for n in ("BTL_TEMP_RANGE_COUNT", "BATT_TEMP_MIN_TEMP", "BATT_TEMP_MAX_TEMP")]
prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <errno.h>
#include <stddef.h>
#include <stdio.h>
typedef uint64_t u64;
struct vadc_map_pt { int32_t x; int32_t y; };
struct batt_temp_log { void *dev; const struct vadc_map_pt *map; int map_size; };
#define dev_err(dev, ...) ((void)(dev))
#define ARRAY_SIZE(a) (sizeof(a)/sizeof((a)[0]))
/* Linux include/linux/fixp-arith.h, fixp_linear_interpolate */
static inline int fixp_linear_interpolate(int x0, int y0, int x1, int y1, int x)
{
    if (y0 == y1 || x == x0) return y0;
    if (x1 == x0 || x == x1) return y1;
    return y0 + ((y1 - y0) * (x - x0) / (x1 - x0));
}
"""
suffix = r"""
static void check_map(const struct vadc_map_pt *map, int size)
{
    struct batt_temp_log b = { .map = map, .map_size = size };
    assert(size > 2);
    assert(adc_to_temp_map(&b, map[0].x + 1) == map[0].y);
    assert(adc_to_temp_map(&b, map[size-1].x - 1) == map[size-1].y);
    assert(temp_to_adc_map(&b, map[0].y - 1) == (u64)map[0].x);
    assert(temp_to_adc_map(&b, map[size-1].y + 1) == (u64)map[size-1].x);
    for (int i = 0; i < size; ++i) {
        assert(adc_to_temp_map(&b, map[i].x) == map[i].y);
        assert(temp_to_adc_map(&b, map[i].y) == (u64)map[i].x);
        if (i) {
            assert(map[i-1].x > map[i].x && map[i-1].y < map[i].y);
            int x = (map[i-1].x + map[i].x) / 2;
            int y = adc_to_temp_map(&b, x);
            assert(y >= map[i-1].y && y <= map[i].y);
            int t = (map[i-1].y + map[i].y) / 2;
            u64 a = temp_to_adc_map(&b, t);
            assert(a >= (u64)map[i].x && a <= (u64)map[i-1].x);
        }
    }
}
int main(void)
{
    check_map(adc_gen4_batt_therm_100k_map, ARRAY_SIZE(adc_gen4_batt_therm_100k_map));
    check_map(adc_gen4_batt_therm_10k_map, ARRAY_SIZE(adc_gen4_batt_therm_10k_map));
    struct batt_temp_log b = {0};
    int t[BTL_TEMP_RANGE_COUNT] = {-40000,-20000,0,20000,40000,60000,80000,98000};
    assert(validate_thresholds(&b, t) == 0);
    t[0] = -39999; assert(validate_thresholds(&b, t) == -EINVAL); t[0] = -40000;
    t[2] = t[1]; assert(validate_thresholds(&b, t) == -EINVAL); t[2] = 0;
    t[7] = 98001; assert(validate_thresholds(&b, t) == -EINVAL);
    puts("PASS: battery thermistor tables and threshold checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *defines, *tables, *functions, suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
