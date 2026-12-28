#!/usr/bin/env python3
"""Run selected original AW882xx binary parser functions with host fixtures."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/aw882xx_dlkm"


def declaration(text, pattern, semicolon=False):
    """Extract a named C declaration or function with its original body."""
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise ValueError("Missing declaration: " + pattern)
    start = match.start()
    brace = text.index("{", match.end())
    depth = 1
    pos = brace + 1
    while depth:
        if text[pos] == "{":
            depth += 1
        elif text[pos] == "}":
            depth -= 1
        pos += 1
    if semicolon:
        if text[pos] != ";":
            raise ValueError("Missing semicolon")
        pos += 1
    return text[start:pos]


def main():
    header = (DRIVER / "aw882xx_bin_parse.h").read_text()
    source = (DRIVER / "aw882xx_bin_parse.c").read_text()
    macro = next(line for line in header.splitlines() if line.startswith("#define GET_32_DATA"))
    declarations = [declaration(header, r"^enum data_version_enum\s*", True)]
    declarations += [declaration(header, r"^struct " + name + r"\s*", True)
                     for name in ("bin_header_info", "bin_container", "aw_bin")]
    functions = [declaration(source, r"^int " + name + r"\s*\(")
                 for name in ("aw_check_sum", "aw_check_data_version", "aw_check_register_num_v1")]
    fixture = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <assert.h>
#define BIN_NUM_MAX 100
#define DBG(...) ((void)0)
#define DBG_ERR(...) ((void)0)
"""
    checks = r"""
int main(void)
{
    struct aw_bin *bin = calloc(1, sizeof(*bin) + 32);
    assert(bin);
    struct bin_header_info *h = &bin->header_info[0];
    unsigned char *data = bin->info.data;
    h->valid_data_addr = 0;
    h->header_len = 0;
    h->bin_data_len = 8;
    data[4] = 1; data[5] = 2; data[6] = 3; data[7] = 4;
    data[0] = 10;
    assert(aw_check_sum(bin, 0) == 0);
    data[0] = 11;
    assert(aw_check_sum(bin, 0) == -EINVAL);
    h->bin_data_ver = DATA_VERSION_V1;
    assert(aw_check_data_version(bin, 0) == 0);
    h->bin_data_ver = DATA_VERSION_MAX;
    assert(aw_check_data_version(bin, 0) == -EINVAL);
    h->bin_data_len = 8;
    h->reg_byte_len = 1; h->data_byte_len = 1;
    data[0] = 2; data[1] = 0; data[2] = 0; data[3] = 0;
    assert(aw_check_register_num_v1(bin, 0) == 0);
    assert(h->reg_num == 2 && h->valid_data_len == 4 && h->valid_data_addr == 4);
    h->valid_data_addr = 0;
    data[0] = 3;
    assert(aw_check_register_num_v1(bin, 0) == -EINVAL);
    free(bin);
    puts("PASS: 7 simulated AW882xx binary parser checks");
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "test.c").write_text("\n".join([fixture, macro, *declarations, *functions, checks]))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-Wno-sign-compare", "-Wno-pointer-sign",
                        str(path / "test.c"), "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)


if __name__ == "__main__":
    main()
