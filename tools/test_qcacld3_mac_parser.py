#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Host test of the parser extracted from the patched QCACLD3 checkout."""
import argparse
from pathlib import Path
import subprocess
import tempfile

SHIM = r"""
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <ctype.h>
#define QDF_MAC_ADDR_SIZE 6
struct qdf_mac_addr { unsigned char bytes[QDF_MAC_ADDR_SIZE]; };
static bool qdf_is_macaddr_zero(const struct qdf_mac_addr *m)
{
    const unsigned char zero[QDF_MAC_ADDR_SIZE] = {0};
    return memcmp(m->bytes, zero, sizeof(zero)) == 0;
}
static int hex2bin(unsigned char *out, const char *in, int count)
{
    const char *digits = "0123456789abcdef";
    for (int i = 0; i < count; i++) {
        const char *a = strchr(digits, tolower((unsigned char)in[2*i]));
        const char *b = strchr(digits, tolower((unsigned char)in[2*i+1]));
        if (!a || !b || a == digits + 16 || b == digits + 16)
            return -1;
        out[i] = (a - digits) * 16 + b - digits;
    }
    return 0;
}
"""
TEST = r"""
int main(void)
{
    struct qdf_mac_addr mac = {0};
    const unsigned char expected[6] = {2, 0x11, 0x22, 0x33, 0xaa, 0xff};
    const char *bad[] = {
        "", "wifiaddr: 0x00 0x00 0x00 0x00 0x00 0x00",
        "wifiaddr: 0x02 0x11 0x22", "wifiaddr: 0x02 0x11 0x22 0x33 0xGG 0xff",
        "wifiaddr: 0x2 0x11 0x22 0x33 0xaa 0xff",
        "other: 0x02 0x11 0x22 0x33 0xaa 0xff"
    };
    if (!hdd_parse_zte_mac("wifiaddr: 0x02 0x11 0x22 0x33 0xAA 0xff\n", &mac)
        || memcmp(mac.bytes, expected, sizeof(expected)))
        return 1;
    for (unsigned int i = 0; i < sizeof(bad)/sizeof(bad[0]); i++)
        if (hdd_parse_zte_mac(bad[i], &mac))
            return 2;
    puts("7 host parser cases passed");
    return 0;
}
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    a = p.parse_args()
    root = a.source
    if not (root / "core/hdd/src/wlan_hdd_cfg.c").is_file():
        root = root / "vendor/qcom/opensource/wlan/qcacld-3.0"
    path = root / "core/hdd/src/wlan_hdd_cfg.c"
    source = path.read_text()
    start = source.index("static bool hdd_parse_zte_mac(")
    end = source.index("\n}\n", start) + len("\n}\n")
    with tempfile.TemporaryDirectory(prefix="qcacld3-parser-") as tmp:
        c, exe = Path(tmp) / "test.c", Path(tmp) / "test"
        c.write_text(SHIM + source[start:end] + TEST)
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(c), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)


if __name__ == "__main__":
    main()
