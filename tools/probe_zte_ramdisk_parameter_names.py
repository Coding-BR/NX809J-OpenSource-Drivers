#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Search plausible parameter names in Kbuild-generated primitive signatures."""
import argparse
import itertools
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zlib

POINTERS = ["unsigned char *", "char *", "signed char *", "const unsigned char *",
            "const char *", "void *", "const void *", "u8 *", "const u8 *",
            "s8 *", "u32 *", "int *"]
LENGTHS = ["int", "unsigned int", "long", "unsigned long", "short",
           "unsigned short", "char", "unsigned char", "signed char", "u8",
           "u16", "u32", "size_t", "ssize_t", "bool"]
RETURNS = ["int", "long", "unsigned int", "unsigned long", "short",
           "unsigned short", "ssize_t", "void"]
NAMES = list(dict.fromkeys("""
val len buf buffer data value size count length ptr p val_ptr data_ptr buf_ptr
value_ptr src dst source input output in out src_buf dst_buf data_buf user_buf
kbuf ubuf buf_data buf_size buf_len data_size data_len data_length size_byte
len_buf len_data len_val len_in len_out write_len write_buf write_data
wdata wlen wbuf write_size write_len num n nr bytes byte size_len
size_of_buf buff buff_size buff_len buffer_size buffer_len buffer_data
read_buf write_buf size_bytes len_bytes offset off pos pos_len
flag flags magic magic_num reboot_flag reboot_mode reboot_reason reason
reason_val reason_code boot_reason boot_mode mode msg message cmd command
reboot_cmd reboot_type reboot_msg reboot_data reboot_len reboot_size
ramdisk ramdisk_data ramdisk_buf ramdisk_len ramdisk_size
val_size val_len value_len value_size val_data val_buf value_buf
input_len input_size input_buf input_data input_val
buf_in buf_out bufsize buflen datalen datasize datalen_bytes
num_bytes nr_bytes nbytes size_in_bytes bytes_to_write
data_in data_out write_val write_value write_length
addr address vaddr base data_addr data_value data_val
buff_len content contents content_len buffer_length
para param parameter args arg arg1 arg2 val1 val2
pbuf pdata pval plen p_data p_buf p_val p_len
v value_buf value_data value_length length_data length_buf size_buf size_data size_val
sz len1 len2 ulen u_len byte_len len_byte reboot_val reboot_value
reboot_flag_val wdt_flag wdt_value reboot_flag_len reboot_reason_len
reboot_reason_val write_data_len write_data_size buf_size_bytes
unsigned u8_buf u8_len char_buf data_len_bytes
""".split()))
TARGET = 0x202c6005


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    cases = list(itertools.product(RETURNS, POINTERS, LENGTHS))
    with tempfile.TemporaryDirectory(prefix="nx809j-parameter-probe-") as tmp:
        root = Path(tmp)
        (root / "Makefile").write_text("obj-m += matrix.o confirm.o\n")
        source = ["#include <linux/module.h>"]
        for i, (ret, ptr, length) in enumerate(cases):
            body = "return;" if ret == "void" else "return 0;"
            source += [f"{ret} probe_{i}({ptr} val, {length} len) {{ {body} }}",
                       f"EXPORT_SYMBOL(probe_{i});"]
        (root / "matrix.c").write_text("\n".join(source) + "\n")
        make = ["make", "-s", "-C", str(a.kernel_source.resolve()),
                "O=" + str(a.kernel_out.resolve()), "ARCH=arm64", "LLVM=1",
                "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(root)]
        subprocess.run(make + ["matrix.o"], check=True)
        generator = a.kernel_out.resolve() / "scripts/gendwarfksyms/gendwarfksyms"
        names = "".join(f"probe_{i}\n" for i in range(len(cases)))
        result = subprocess.run([str(generator), "-s", "--dump-versions", str(root / "matrix.o")],
                                input=names, capture_output=True, text=True, check=True)
        crcs = {n: int(c, 16) for n, c in re.findall(r"#SYMVER (probe_\d+) (0x[0-9a-f]+)", result.stdout)}
        expanded = dict(line.split(" ", 1) for line in result.stderr.splitlines()
                        if re.match(r"^probe_\d+ ", line))
        if len(crcs) != len(cases) or len(expanded) != len(cases):
            raise SystemExit("Incomplete compiler output")
        matches = []
        for i, (ret, ptr, length) in enumerate(cases):
            key = f"probe_{i}"
            text = expanded[key]
            if zlib.crc32(text.encode()) != crcs[key]:
                raise SystemExit("CRC calibration failed")
            pre, rest = text.split(" val , formal_parameter ", 1)
            middle, post = rest.split(" len ) -> ", 1)
            prefix = (pre + " ").encode()
            separator = (" , formal_parameter " + middle + " ").encode()
            suffix = (" ) -> " + post).encode()
            for first in NAMES:
                crc = zlib.crc32(prefix + first.encode() + separator)
                for second in NAMES:
                    if zlib.crc32(second.encode() + suffix, crc) == TARGET:
                        matches.append({"return": ret, "pointer": ptr, "length": length,
                                        "first_name": first, "second_name": second})
        confirmed = []
        for match in matches:
            ret, ptr, length = (match[k] for k in ("return", "pointer", "length"))
            first, second = (match[k] for k in ("first_name", "second_name"))
            (root / "confirm.c").write_text("#include <linux/module.h>\n"
                f"{ret} zte_ramdisk_reboot_write({ptr} {first}, {length} {second}) {{ "
                + ("return;" if ret == "void" else "return 0;") + " }\n"
                "EXPORT_SYMBOL(zte_ramdisk_reboot_write);\n")
            subprocess.run(make + ["confirm.o"], check=True)
            cmd = (root / ".confirm.o.cmd").read_text()
            if not re.search(r"^#SYMVER zte_ramdisk_reboot_write 0x202c6005$", cmd, re.M):
                raise SystemExit("Compiler confirmation failed")
            confirmed.append(match)
    report = {"scope": "Bounded primitive signatures and parameter names. CRC matches do not prove unique types.",
              "stock_crc": hex(TARGET), "signature_count": len(cases), "name_count": len(NAMES),
              "tested_combinations": len(cases) * len(NAMES) ** 2, "compiler_confirmed": confirmed}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
