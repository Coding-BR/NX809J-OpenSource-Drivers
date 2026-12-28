#!/usr/bin/env python3
"""Check original zsmalloc class lookup and statistics with a 4 KiB page model."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/zsmalloc/zsmalloc.c").read_text()
names = ["get_size_class_index", "zs_lookup_class_index", "zs_get_total_pages", "zs_huge_class_size"]

def extract(name):
    m = re.search(r"^(?:static )?(?:int|unsigned int|unsigned long|size_t) " + name + r"\(", source, re.M)
    if not m:
        raise ValueError(name)
    start = source.index("{", m.end())
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if not depth:
            return source[m.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#define likely(x) (x)
#define min_t(t, a, b) ((t)(a) < (t)(b) ? (t)(a) : (t)(b))
#define DIV_ROUND_UP(n, d) (((n) + (d) - 1) / (d))
/* ARM64, 4 KiB pages, 8-page maximum chain. */
#define ZS_MIN_ALLOC_SIZE 32
#define ZS_SIZE_CLASS_DELTA 16
#define ZS_SIZE_CLASSES 255
struct size_class { unsigned int index; };
struct zs_pool { struct size_class *size_class[ZS_SIZE_CLASSES]; long pages_allocated; };
static unsigned long atomic_long_read(long *p) { return *p; }
static size_t huge_class_size = 3072;
"""
main = r"""
int main(void) {
    struct size_class classes[ZS_SIZE_CLASSES]; struct zs_pool pool = {0};
    for (unsigned int i = 0; i < ZS_SIZE_CLASSES; i++) {
        classes[i].index = i; pool.size_class[i] = &classes[i];
    }
    for (unsigned int size = 1; size <= 4096; size++) {
        unsigned int expected = size <= 32 ? 0 : (size - 32 + 15) / 16;
        if (expected > 254) expected = 254;
        assert(zs_lookup_class_index(&pool, size) == expected);
    }
    assert(get_size_class_index(8192) == 254);
    pool.pages_allocated = 17; assert(zs_get_total_pages(&pool) == 17);
    assert(zs_huge_class_size(&pool) == 3072);
    puts("PASS: 4099 simulated zsmalloc class and statistics checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
