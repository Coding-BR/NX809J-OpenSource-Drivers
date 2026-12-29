#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected public field offsets with read-only device kernel BTF."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess

from elftools.elf.elffile import ELFFile

STRUCTS = ("wiphy", "wireless_dev", "ieee80211_channel", "ieee80211_supported_band",
           "net_device", "sk_buff")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("device-btf", "kernel-source", "kernel-out", "clang-bin", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--struct", action="append", dest="structs",
                   help="Additional public struct name to compare")
    p.add_argument("--btf-base", type=Path, help="Base BTF for a split module")
    p.add_argument("--struct-only", action="store_true",
                   help="Compare only the structures specified with --struct")
    a = p.parse_args()
    if a.struct_only and not a.structs:
        p.error("--struct-only requires at least one --struct")
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    bpftool = ["bpftool"]
    if a.btf_base:
        bpftool.extend(["-B", str(a.btf_base)])
    btf = json.loads(subprocess.check_output(
        [*bpftool, "-j", "btf", "dump", "file", str(a.device_btf), "format", "raw"],
        text=True))["types"]
    entries = []
    source = ["#include <linux/module.h>", "#include <linux/netdevice.h>",
              "#include <linux/skbuff.h>", "#include <linux/device.h>",
              "#include <linux/workqueue.h>", "#include <linux/mutex.h>",
              "#include <linux/kobject.h>", "#include <linux/spinlock.h>",
              "#include <net/cfg80211.h>", "#include <net/mac80211.h>",
              'const unsigned long abi_layout[] __attribute__((used,section(".abi_layout"))) = {']
    names = (a.structs or ()) if a.struct_only else (*STRUCTS, *(a.structs or ()))
    for name in dict.fromkeys(names):
        if not re.fullmatch(r"[A-Za-z_]\w*", name):
            raise ValueError(f"Invalid struct name {name}")
        matches = [t for t in btf if t.get("kind") == "STRUCT" and
                   t.get("name") == name and "members" in t]
        if len(matches) != 1:
            raise ValueError(f"Expected one BTF definition of {name}, got {len(matches)}")
        t = matches[0]
        entries.append((name, "sizeof", t["size"]))
        source.append(f"sizeof(struct {name}),")
        for m in t["members"]:
            field = m.get("name", "")
            if (not re.fullmatch(r"[A-Za-z_]\w*", field) or "bitfield_size" in m
                    or m["bits_offset"] % 8):
                continue
            entries.append((name, field, m["bits_offset"] // 8))
            source.append(f"__builtin_offsetof(struct {name}, {field}),")
    source.extend(["};", 'MODULE_LICENSE("GPL");'])
    (out / "abi_probe.c").write_text("\n".join(source) + "\n")
    (out / "Makefile").write_text("obj-m += abi_probe.o\n")
    env = os.environ.copy()
    env["PATH"] = str(a.clang_bin.resolve()) + os.pathsep + env["PATH"]
    command = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(a.kernel_out.resolve()),
               "ARCH=arm64", "LLVM=1", "M=" + str(out), "KCFLAGS=-ferror-limit=0", "abi_probe.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    with (out / "abi_probe.o").open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64")
        data = elf.get_section_by_name(".abi_layout").data()
    values = struct.unpack("<" + "Q" * (len(data) // 8), data)
    if len(values) != len(entries):
        raise ValueError("Unexpected layout probe size")
    checks = [{"struct": name, "field": field, "device": expected, "candidate": value}
              for (name, field, expected), value in zip(entries, values)]
    report = {"device_btf_sha256": hashlib.sha256(a.device_btf.read_bytes()).hexdigest(),
              "checks": checks, "checked": len(checks),
              "differences": sum(c["device"] != c["candidate"] for c in checks),
              "limitations": ["Only named byte-aligned non-bitfield members and structure sizes.",
                              "No proof of full type graphs, CRCs or runtime behavior."]}
    if a.btf_base:
        report["base_btf_sha256"] = hashlib.sha256(a.btf_base.read_bytes()).hexdigest()
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f'{report["checked"]} checks, {report["differences"]} differences')


if __name__ == "__main__":
    main()
