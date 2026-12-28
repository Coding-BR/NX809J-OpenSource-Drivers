#!/usr/bin/env python3
"""Exercise the original HFI command-buffer size validator on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/msm_hfi_core"


def extract(text, pattern, semicolon=False):
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise ValueError("Missing declaration: " + pattern)
    pos = text.index("{", match.end()) + 1
    depth = 1
    while depth:
        depth += (text[pos] == "{") - (text[pos] == "}")
        pos += 1
    if semicolon:
        assert text[pos] == ";"
        pos += 1
    return text[match.start():pos]


def main():
    header = (DRIVER / "inc/hfi_dbg_packet.h").read_text()
    source = (DRIVER / "src/hfi_dbg_packet.c").read_text()
    lines = header.splitlines()
    defines = []
    for name in ("HFI_ERROR", "HFI_HEADER_CMD_BUFF_TYPE_START_BIT", "GET_HEADER_SIZE"):
        index = next(i for i, line in enumerate(lines) if re.match(r"#define\s+" + name + r"\b", line))
        defines.append(lines[index])
        while lines[index].endswith("\\"):
            index += 1
            defines.append(lines[index])
    structure = extract(header, r"^struct hfi_header\b\s*", True)
    validator = extract(source, r"^static int hfi_validate_cmd_buff_size\s*\(")
    fixture = r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t u32;
typedef uint16_t u16;
#define HFI_CORE_ERR(...) ((void)0)
"""
    checks = r"""
int main(void)
{
    struct hfi_header h = {0};
    h.cmd_buff_info = (7u << HFI_HEADER_CMD_BUFF_TYPE_START_BIT) | sizeof(h);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h) - 1, 0) == -HFI_ERROR);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h), 0) == 0);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h), 1) == -HFI_ERROR);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h) + 8, 8) == 0);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h) + 8, 9) == -HFI_ERROR);
    h.cmd_buff_info = (3u << HFI_HEADER_CMD_BUFF_TYPE_START_BIT) | (sizeof(h) + 4);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h) + 8, 4) == 0);
    assert(hfi_validate_cmd_buff_size(&h, sizeof(h) + 8, 5) == -HFI_ERROR);
    puts("PASS: 7 simulated HFI command buffer size checks");
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "test.c").write_text("\n".join([fixture, *defines, structure, validator, checks]))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        str(path / "test.c"), "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)


if __name__ == "__main__":
    main()
