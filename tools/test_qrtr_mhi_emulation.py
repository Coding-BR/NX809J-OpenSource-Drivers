#!/usr/bin/env python3
"""Compare QRTR MHI send, receive and power callbacks using synthetic services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ["send_ok", "send_retry", "send_interrupted", "send_error", "pull_error",
         "pull_ok", "dl_ok", "dl_invalid", "dl_reset", "ul", "remove",
         "suspend", "resume"]

def exercise(path, case):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        syms = elf.get_section_by_name(".symtab")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        base = lambda i: 0x10000000 + i * 0x100000
        mapped, calls = set(), {}
        def map_section(i):
            if i in mapped:
                return
            sec = elf.get_section(i)
            size = max(4096, (sec["sh_size"] + 4095) & ~4095)
            if size > 0x100000:
                raise ValueError("Section too large")
            uc.mem_map(base(i), size)
            if sec["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(i), sec.data())
            mapped.add(i)
        def symbol(name):
            found = syms.get_symbol_by_name(name)
            if not found:
                raise ValueError("Missing symbol " + name)
            s = found[0]
            map_section(s["st_shndx"])
            return base(s["st_shndx"]) + s["st_value"]
        ti = elf.get_section_index(".text")
        map_section(ti)
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] != ti:
                continue
            table = elf.get_section(rs["sh_link"])
            for r in rs.iter_relocations():
                loc = base(ti) + r["r_offset"]
                sym = table.get_symbol(r["r_info_sym"])
                kind, idx = r["r_info_type"], sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if kind not in (282, 283):
                        raise ValueError("Unexpected external relocation")
                    calls[loc] = sym.name
                    continue
                if not isinstance(idx, int):
                    raise ValueError("Unexpected relocation target")
                map_section(idx)
                target = base(idx) + sym["st_value"] + r["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                elif kind in (282, 283):
                    word = (word & ~0x3ffffff) | (((target - loc) >> 2) & 0x3ffffff)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        qdev, mhi, skb, result_ptr, payload = [0x210000 + i*0x1000 for i in range(5)]
        def w64(addr, val):
            uc.mem_write(addr, struct.pack("<Q", val & 0xffffffffffffffff))
        def w32(addr, val):
            uc.mem_write(addr, struct.pack("<I", val & 0xffffffff))
        def r32(addr):
            return struct.unpack("<I", uc.mem_read(addr, 4))[0]
        w64(qdev + 0x18, mhi)
        w64(qdev + 0x20, mhi)
        w64(mhi + 0xc0, qdev)
        w32(skb + 0x70, 128)
        w32(skb + 0x74, 32 if case in ("pull_ok", "pull_error") else 0)
        w64(result_ptr, payload)
        w64(result_ptr + 0x08, 64)
        w32(result_ptr + 0x14, -1 if case == "dl_reset" else 0)
        events, queue_count = [], 0
        def hook(machine, address, _size, _unused):
            nonlocal queue_count
            if address not in calls:
                return
            name = calls[address]
            x = [machine.reg_read(r) for r in (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1,
                                                a.UC_ARM64_REG_X2, a.UC_ARM64_REG_X3,
                                                a.UC_ARM64_REG_X4)]
            result = 0
            if name == "wait_for_completion_interruptible":
                events.append([name, x[0] == qdev + 0x28])
                result = -4 if case == "send_interrupted" else 0
            elif name == "__pskb_pull_tail":
                events.append([name, x[0] == skb, x[1]])
                result = 0 if case == "pull_error" else skb
            elif name == "mhi_queue_skb":
                queue_count += 1
                events.append([name, x[0] == mhi, x[1], x[2] == skb, x[3], x[4]])
                result = (-11 if case == "send_retry" and queue_count == 1 else
                          -5 if case == "send_error" else 0)
            elif name == "wait_for_completion":
                events.append([name, x[0] == qdev + 0x48, r32(qdev + 0x48)])
                w32(qdev + 0x48, 1)
            elif name == "sk_skb_reason_drop":
                events.append([name, x[0] == 0, x[1] == skb, x[2]])
            elif name == "qrtr_endpoint_post":
                events.append([name, x[0] == qdev, x[1] == payload, x[2]])
                result = -22 if case == "dl_invalid" else 0
            elif name == "_dev_err":
                events.append([name])
            elif name == "consume_skb":
                events.append([name, x[0] == payload])
            elif name == "complete_all":
                events.append([name, x[0] == qdev + 0x48])
            elif name == "qrtr_endpoint_unregister":
                events.append([name, x[0] == qdev])
            elif name == "mhi_unprepare_from_transfer":
                events.append([name, x[0] == mhi])
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("send_") or case.startswith("pull_"):
            fn, args = "qcom_mhi_qrtr_send", [qdev, skb]
        elif case.startswith("dl_"):
            fn, args = "qcom_mhi_qrtr_dl_callback", [mhi, result_ptr]
        elif case == "ul":
            fn, args = "qcom_mhi_qrtr_ul_callback", [mhi, result_ptr]
        elif case == "remove":
            fn, args = "qcom_mhi_qrtr_remove", [mhi]
        else:
            fn, args = ("qcom_mhi_qrtr_pm_suspend_late" if case == "suspend" else
                        "qcom_mhi_qrtr_pm_resume_early"), [mhi]
        for reg, value in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1), args):
            uc.reg_write(reg, value)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": None if case.startswith("dl_") or case in ("ul", "remove") else ret,
                "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    results = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        results.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    expected = [0, 0, -4, -5, -12, 0, None, None, None, None, None, 0, 0]
    passed = all(r["match"] and r["stock"]["return"] == e for r, e in zip(results, expected))
    events = {r["case"]: r["stock"]["events"] for r in results}
    passed &= sum(e[0] == "mhi_queue_skb" for e in events["send_retry"]) == 2
    passed &= ["wait_for_completion", True, 0] in events["send_retry"]
    passed &= events["dl_ok"] == [["qrtr_endpoint_post", True, True, 64]]
    passed &= events["dl_invalid"] == [["qrtr_endpoint_post", True, True, 64], ["_dev_err"]]
    passed &= events["dl_reset"] == []
    passed &= events["remove"] == [["qrtr_endpoint_unregister", True], ["mhi_unprepare_from_transfer", True]]
    passed &= events["ul"] == [["consume_skb", True], ["complete_all", True]]
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(results), "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
