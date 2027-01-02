#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare source-level error guards in the ramdisk SN extractor."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import tempfile

from compare_ledtrig_functions import inspect


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def variants(source):
    start = source.index("\tline_len = strlen(haystack);", source.index("int extract_sn_info("))
    end = source.index("\n}", start)
    guards = ["value_len >= dest_len", "line_len == value_offset", "value_len >= line_len"]
    head = ("\tline_len = strlen(haystack);\n\tif (!v8)\n\t\tgoto invalid_input;\n"
            "\tvalue_offset = (v8 - haystack) + 3;\n\tvalue_len = line_len - value_offset;\n"
            "\tif (value_offset > line_len)\n\t\tgoto invalid_input;\n")
    invalid = ('\tdev_err(data->dev, "ztedbg invalid sn input %s\\n", haystack);\n'
               '\treturn -1;')
    extract = ('\tdev_err(data->dev, "ztedbg invalid sn extract with input: %s\\n", haystack);\n'
               '\treturn -1;')
    success = ('\tstrncpy(dest, v8 + 3, value_len);\n\tdest[value_len] = 0;\n'
               '\treturn 0;')
    yield "baseline", source
    for order in itertools.permutations(range(3)):
        label = "".join(map(str, order))
        for mode in ("goto", "return", "nested"):
            if mode == "goto":
                body = "".join("\tif (" + guards[i] + ")\n\t\tgoto invalid_extract;\n" for i in order)
                body += success + "\ninvalid_extract:\n" + extract + "\ninvalid_input:\n" + invalid
            elif mode == "return":
                body = "".join("\tif (" + guards[i] + ") {\n" + extract.replace("\t", "\t\t") +
                               "\n\t}\n" for i in order)
                body += success + "\ninvalid_input:\n" + invalid
            else:
                body = "\tif (" + " && ".join("!(" + guards[i] + ")" for i in order) + ") {\n"
                body += success.replace("\t", "\t\t") + "\n\t}\n" + extract + "\ninvalid_input:\n" + invalid
            yield mode + "-" + label, source[:start] + head + body + source[end:]
        for mask in range(1, 8):
            body = ""
            for i in order:
                cond = "unlikely(" + guards[i] + ")" if mask & (1 << i) else guards[i]
                body += "\tif (" + cond + ")\n\t\tgoto invalid_extract;\n"
            body += success + "\ninvalid_extract:\n" + extract + "\ninvalid_input:\n" + invalid
            yield "unlikely-" + str(mask) + "-" + label, source[:start] + head + body + source[end:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "kernel-source", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    source = a.source.read_text()
    stock = inspect(a.stock)["extract_sn_info"]
    with tempfile.TemporaryDirectory(prefix="nx809j-ramdisk-sn-") as tmp:
        root = Path(tmp)
        kernel, module = root / "kernel", root / "module"
        subprocess.run(["cp", "-a", "--reflink=auto", str(a.kernel_out), str(kernel)], check=True)
        module.mkdir()
        (module / "Makefile").write_text("obj-m += zte_ramdisk_reboot.o\n")
        cmd = ["make", "-s", "-C", str(a.kernel_source), "O=" + str(kernel), "ARCH=arm64",
               "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
               "M=" + str(module), "zte_ramdisk_reboot.o"]
        results = {}
        for name, text in variants(source):
            (module / "zte_ramdisk_reboot.c").write_text(text)
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            fn = inspect(module / "zte_ramdisk_reboot.o")["extract_sn_info"]
            results[name] = {"raw_match": fn["raw_sha256"] == stock["raw_sha256"],
                             "external_match": fn["external_branches"] == stock["external_branches"],
                             "size": fn["size"]}
    report = {"stock_sha256": sha(a.stock), "source_sha256": sha(a.source),
              "config_sha256": sha(a.kernel_out / ".config"), "stock_function_size": stock["size"],
              "compiler": subprocess.check_output(["clang", "--version"], text=True).splitlines()[0],
              "scope": "Object-only comparison of bounded source-level guard orders and branch hints.",
              "variants": results}
    a.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
