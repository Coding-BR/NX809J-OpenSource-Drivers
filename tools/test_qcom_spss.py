#!/usr/bin/env python3
"""Exercise original SPSS image-size decoding with simulated MMIO."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qcom-spss/qcom_spss.c").read_text()
start = source.index("int get_spss_image_size(")
body = source.index("{", start)
depth = 0
for end in range(body, len(source)):
    depth += (source[end] == "{") - (source[end] == "}")
    if not depth:
        function = source[start:end + 1]
        break
else:
    raise ValueError("Unclosed function")

preamble = r"""
#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
typedef uint64_t phys_addr_t;
typedef uint32_t u32;
#define __iomem
#define SPSS_RMB_CODE_SIZE_REG_OFFSET 0x1008
#define MCP_SIZE_MUL_FACTOR 4
#define SZ_4K 4096
#define pr_err(...) ((void)0)
static u32 value, mapped_addr;
static int fail, unmapped, checks;
static void *ioremap(u32 addr, size_t size) {
    assert(size == sizeof(u32)); mapped_addr = addr; return fail ? NULL : &value;
}
static u32 readl_relaxed(void *p) { assert(p == &value); return value; }
static void iounmap(void *p) { assert(p == &value); unmapped++; }
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    value = 1024;
    CHECK(get_spss_image_size(0x2000) == 4096);
    CHECK(mapped_addr == 0x3008 && unmapped == 1);
    value = 1025;
    CHECK(get_spss_image_size(0x2000) == -EFAULT && unmapped == 2);
    fail = 1;
    CHECK(get_spss_image_size(0x2000) == -EINVAL && unmapped == 2);
    fail = 0; value = 0;
    CHECK(get_spss_image_size(0x2000) == 0);
    CHECK(get_spss_image_size(0x100002000ULL) == 0 && mapped_addr == 0x3008);
    printf("PASS: %d simulated SPSS image size checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + function + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
