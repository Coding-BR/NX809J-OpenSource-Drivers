#!/usr/bin/env python3
"""Exercise the recovered hardware-fence handle operations on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/msm-hw-fence"


def function(text, name):
    match = re.search(r"(?m)^(?:u32|bool) " + name + r"\([^;]*?\)\s*\{", text)
    if not match:
        raise ValueError("Missing function " + name)
    pos, depth = match.end(), 1
    while depth:
        depth += (text[pos] == "{") - (text[pos] == "}")
        pos += 1
    return text[match.start():pos]


def main():
    source = (DRIVER / "src/hw_fence_drv_priv.c").read_text()
    header = (DRIVER / "include/hw_fence_drv_priv.h").read_text()
    synx = (DRIVER / "ext/synx_interop.h").read_text()
    defines = []
    for name, text in (("HW_FENCE_HANDLE_TABLE_SHIFT", header),
                       ("HW_FENCE_HANDLE_INDEX_MASK", header),
                       ("HW_FENCE_HANDLE_TABLE_MASK", header),
                       ("SYNX_HW_FENCE_HANDLE_FLAG", synx)):
        match = re.search(r"(?m)^#define\s+" + name + r"\s+[^\n]+", text)
        if not match:
            raise ValueError("Missing definition " + name)
        defines.append(match.group())
    fixture = r"""
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t u32;
typedef uint64_t u64;
struct hw_fence_driver_data { u32 drv_id; };
#define BIT(n) (1UL << (n))
#define GENMASK(h, l) (((~0UL) >> (63 - (h))) & (~0UL << (l)))
"""
    checks = r"""
int main(void) {
    struct hw_fence_driver_data a = { .drv_id = 3 }, b = { .drv_id = 2 };
    u32 h = hw_fence_index_to_handle(&a, 0x1234);
    assert(h == 0x98001234U);
    assert(hw_fence_handle_to_index(&a, h) == 0x1234U);
    assert(hw_fence_is_valid_hw_fence_handle(&a, h));
    assert(!hw_fence_is_valid_hw_fence_handle(&b, h));
    assert(!hw_fence_is_valid_hw_fence_handle(&a, h & ~SYNX_HW_FENCE_HANDLE_FLAG));
    assert(hw_fence_index_to_handle(NULL, 7) == 0x80000007U);
    assert(hw_fence_is_valid_hw_fence_handle(NULL, 0x80000007U));
    assert(!hw_fence_is_valid_hw_fence_handle(NULL, h));
    puts("PASS: 8 simulated hardware fence handle checks");
    return 0;
}
"""
    funcs = [function(source, name) for name in
             ("hw_fence_index_to_handle", "hw_fence_handle_to_index",
              "hw_fence_is_valid_hw_fence_handle")]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "test.c").write_text("\n".join([fixture, *defines, *funcs, checks]))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Wno-unused-parameter",
                        "-Werror", str(path / "test.c"), "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)


if __name__ == "__main__":
    main()
