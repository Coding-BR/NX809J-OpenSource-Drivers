#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare isolated ARM64 ring routines in a stock module and a rebuilt object.

This is a bounded Unicorn instruction harness, not a kernel or module loader.
Only the relocations and kernel stubs needed by the tested routines are supported.
"""
import argparse
import hashlib
import itertools
import json
import random
import re
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STOCK_SHA256 = "3303f532b1635e3997406699f65abd4e69e51e0865e1b0884995c0596d4ee81d"
ARGS = [getattr(arm, "UC_ARM64_REG_X" + str(i)) for i in range(8)]
STUB = 0x07000000
STOP = STUB + 0xf000
RING = 0x60000000
OUTPUT = RING + 0x8000
OPS = ("addItem", "dump", "dumpToBuf", "clear", "getCnt", "getSize",
       "setSize", "isEmpty", "isFull", "debug", "getMostFrequent")
ENQUEUE_CALL_ARGS = {"migrate_busy_time_addition": 3, "task_fits_max": 2,
                     "walt_cfs_enqueue_task": 2, "fixup_cumulative_runnable_avg": 3,
                     "inc_rq_walt_stats": 2, "sched_update_nr_prod": 2, "update_rq_clock": 1}
SETCPU_CALL_ARGS = {"walt_update_task_ravg": 5, "update_cluster_load_subtractions": 4,
                    "raw_spin_rq_lock_nested": 2, "raw_spin_rq_unlock": 1,
                    "system_32bit_el0_cpumask": 0, "_printk_deferred": 8, "cycle": 2}
HISTORY_CALL_ARGS = {"nbia_task_demand_boost": 2, "fixup_walt_sched_stats_common": 4,
                     "sched_update_nr_prod": 2, "update_rq_clock": 1}
RAVG_CALL_ARGS = {"update_history": 5, "fixup_walt_sched_stats_common": 4,
                  "sched_update_nr_prod": 2, "account_yields": 1, "update_rq_clock": 1}
FUNCTIONS = ("isEmpty", "isFull", "getCnt", "getSize", "setSize", "debug",
             "clear", "addItem", "getMostFrequent", "dump", "print", "printAttr",
             "dumpToBuf")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Image:
    def __init__(self, path):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.symbols = {}
        self.function_sizes = {}
        self.function_addresses = {}
        self.stubs = {}
        self.logs = []
        self.reset_heap()
        for address, size in ((STUB, 0x10000), (RING, 0x100000), (0x70000000, 0x100000)):
            uc.mem_map(address, size)
        uc.mem_write(0x70001000, bytes(0x20 if i in (9, 10, 11, 12, 13, 32) else 0
                                        for i in range(256)))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, RING + 0xa000)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL":
                raise ValueError("Expected a relocatable ARM64 ELF")
            table = elf.get_section_by_name(".symtab")
            bases = {}
            address = 0x1000000
            for index, section in enumerate(elf.iter_sections()):
                if not section["sh_flags"] & 2 or not section["sh_size"]:
                    continue
                size = (section["sh_size"] + 4095) & ~4095
                bases[index] = address
                uc.mem_map(address, size)
                if section["sh_type"] != "SHT_NOBITS":
                    uc.mem_write(address, section.data())
                address += size

            def resolve(symbol):
                index = symbol["st_shndx"]
                if isinstance(index, int):
                    return bases.get(index, 0) + symbol["st_value"]
                if index == "SHN_ABS":
                    return symbol["st_value"]
                if index == "SHN_UNDEF" and symbol.name == "cpu_scale":
                    normal = table.get_symbol_by_name("sau_normal_util")[0]
                    return bases[normal["st_shndx"]] + normal["st_value"] + 0x1000
                if index == "SHN_UNDEF" and symbol.name == "arch_freq_scale":
                    runqueue = table.get_symbol_by_name("walt_rq")[0]
                    return bases[runqueue["st_shndx"]] + runqueue["st_value"] + 0x1000
                if index == "SHN_UNDEF" and symbol.name == "runqueues":
                    runqueue = table.get_symbol_by_name("walt_rq")[0]
                    return bases[runqueue["st_shndx"]] + runqueue["st_value"] + 0x10000
                if index == "SHN_UNDEF" and symbol.name == "__per_cpu_offset":
                    return RING + 0xf0000
                if index == "SHN_UNDEF" and symbol.name in ("init_task", "vendor_data_pad"):
                    return RING + (0xd0000 if symbol.name == "init_task" else 0xd8000)
                if index == "SHN_UNDEF" and symbol.name == "_ctype":
                    return 0x70001000
                if index == "SHN_UNDEF" and symbol.name:
                    if symbol.name not in self.stubs:
                        self.stubs[symbol.name] = STUB + 16 * len(self.stubs)
                        if self.stubs[symbol.name] >= STOP:
                            raise ValueError("Too many external symbols")
                    return self.stubs[symbol.name]
                return 0

            for symbol in table.iter_symbols():
                if symbol.name and isinstance(symbol["st_shndx"], int) and symbol["st_shndx"] in bases:
                    self.symbols[symbol.name] = resolve(symbol)
                    self.function_sizes[symbol.name] = symbol["st_size"]
                    self.function_addresses.setdefault(symbol.name, []).append(resolve(symbol))
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] not in bases:
                    continue
                base = bases[section["sh_info"]]
                for relocation in section.iter_relocations():
                    kind = relocation["r_info_type"]
                    place = base + relocation["r_offset"]
                    target = resolve(table.get_symbol(relocation["r_info_sym"])) + relocation["r_addend"]
                    if kind == 0:
                        continue
                    if kind in (257, 260):
                        value = target if kind == 257 else target - place
                        uc.mem_write(place, struct.pack("<Q", value & ((1 << 64) - 1)))
                        continue
                    if kind in (258, 261):
                        value = target if kind == 258 else target - place
                        uc.mem_write(place, struct.pack("<I", value & 0xffffffff))
                        continue
                    instruction = struct.unpack("<I", uc.mem_read(place, 4))[0]
                    if kind in (282, 283):
                        delta = target - place
                        if not -(1 << 27) <= delta < (1 << 27):
                            raise ValueError("Branch relocation out of range")
                        instruction = (instruction & 0xfc000000) | ((delta >> 2) & 0x3ffffff)
                    elif kind in (275, 276):
                        delta = ((target & ~4095) - (place & ~4095)) >> 12
                        instruction = (instruction & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif kind == 277:
                        instruction = (instruction & ~0x003ffc00) | ((target & 4095) << 10)
                    elif kind in (278, 284, 285, 286, 299):
                        shift = {278: 0, 284: 1, 285: 2, 286: 3, 299: 4}[kind]
                        instruction = (instruction & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    elif kind in (273, 280):
                        instruction = (instruction & ~0x00ffffe0) | ((((target - place) >> 2) & 0x7ffff) << 5)
                    elif kind == 279:
                        instruction = (instruction & ~0x0007ffe0) | ((((target - place) >> 2) & 0x3fff) << 5)
                    else:
                        raise ValueError("Unsupported relocation " + str(kind))
                    uc.mem_write(place, struct.pack("<I", instruction))
        external = {address: name for name, address in self.stubs.items()}
        uc.hook_add(UC_HOOK_CODE, lambda machine, pc, size, _: self.stub(machine, pc, external),
                    begin=STUB, end=STOP - 1)
        for name in ("createRingBuffer", "destroyRingBuffer", "nbia_start_worker", "nbia_stop_worker",
                     "update_smart_freq_capacities_one_cluster", "init_new_task_load",
                     "nbia_wakeup_new_task", "sched_update_nr_prod"):
            address = self.symbols.get(name)
            if address:
                uc.hook_add(UC_HOOK_CODE, lambda machine, pc, size, _: self.stub(machine, pc, external),
                            begin=address, end=address)

    def reset_heap(self):
        self.heap = RING + 0x20000
        self.allocations = []
        self.frees = []
        self.queued = []
        self.affinity_calls = []
        self.queue_success = True
        self.test_task = RING + 0xb000
        self.affinity_result = 0
        self.fail_alloc = False
        self.normal_calls = []
        self.scheduler_calls = []
        self.scheduler_result = 0
        self.init_mode = False
        self.init_failure = None
        self.init_calls = []
        self.now = 0
        self.amu_values = [0] * 4
        self.amu_supported = True
        self.amu_reads = 0
        self.config_mode = False
        self.config_name = 0
        self.config_calls = []
        self.freq_mode = False
        self.freq_clusters = []
        self.wake_mode = False
        self.wake_calls = []
        self.ilb_mode = False
        self.ilb_idle = 0
        self.ilb_calls = []
        self.misfit_mode = False
        self.misfit_fits = False
        self.misfit_calls = []
        self.fit_mode = False
        self.fit_uclamp = (0, 0)
        self.fit_calls = []
        self.enqueue_mode = False
        self.enqueue_fits = 0
        self.enqueue_calls = []
        self.setcpu_mode = False
        self.setcpu_calls = []
        self.history_mode = False
        self.history_boost = 0
        self.history_calls = []
        self.ravg_mode = False
        self.ravg_calls = []

    def enable_counter_simulation(self):
        start = self.symbols["safg_sau_update_tick_handler"]
        end = start + self.function_sizes["safg_sau_update_tick_handler"]
        for address in range(start, end, 4):
            word = struct.unpack("<I", self.uc.mem_read(address, 4))[0]
            opcode, reg = word & ~31, word & 31
            if opcode not in (0xd5380400, 0xd53bd400, 0xd53bd420, 0xd53bd440, 0xd53bd460):
                continue
            self.uc.mem_write(address, struct.pack("<I", 0xd503201f))

            def simulate(uc, pc, size, data, opcode=opcode, reg=reg):
                if opcode == 0xd5380400:
                    value = (1 << 44) if self.amu_supported else 0
                else:
                    index = (opcode - 0xd53bd400) // 32
                    value = self.amu_values[index]
                    self.amu_reads += 1
                if reg != 31:
                    uc.reg_write(getattr(arm, "UC_ARM64_REG_X" + str(reg)), value)

            self.uc.hook_add(UC_HOOK_CODE, simulate, begin=address, end=address)

    def ravg_stub(self, uc, name):
        arguments = tuple(uc.reg_read(register) for register in ARGS[:RAVG_CALL_ARGS[name]])
        self.ravg_calls.append((name, arguments))
        uc.reg_write(ARGS[0], 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

    def history_stub(self, uc, name):
        arguments = tuple(uc.reg_read(register) for register in ARGS[:HISTORY_CALL_ARGS[name]])
        self.history_calls.append((name, arguments))
        result = arguments[1] + self.history_boost if name == "nbia_task_demand_boost" else 0
        uc.reg_write(ARGS[0], result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

    def setcpu_stub(self, uc, name):
        arguments = tuple(uc.reg_read(register) for register in ARGS[:SETCPU_CALL_ARGS[name]])
        if name == "_printk_deferred":
            def read_string(pointer):
                value = bytearray()
                for offset in range(256):
                    byte = bytes(uc.mem_read(pointer + offset, 1))
                    if byte == b"\0":
                        return value.decode()
                    value.extend(byte)
                raise ValueError("Unterminated WALT diagnostic string")

            fmt = read_string(arguments[0])
            specs = re.findall(r"%(?:ll?[dux]|[diuxs%])", fmt)
            values = []
            for spec, value in zip((spec for spec in specs if spec != "%%"), arguments[1:]):
                values.append(read_string(value) if spec == "%s" else value if "l" in spec else value & 0xffffffff)
            arguments = (fmt, *values)
        self.setcpu_calls.append((name, arguments))
        result = RING + 0xb1000 if name == "system_32bit_el0_cpumask" else 123 if name == "cycle" else 0
        uc.reg_write(ARGS[0], result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

    def enqueue_stub(self, uc, name):
        arguments = tuple(uc.reg_read(register) for register in ARGS[:ENQUEUE_CALL_ARGS[name]])
        self.enqueue_calls.append((name, arguments))
        uc.reg_write(ARGS[0], self.enqueue_fits if name == "task_fits_max" else 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

    def stub(self, uc, pc, external):
        if self.ravg_mode:
            name = external.get(pc)
            if pc == self.symbols.get("sched_update_nr_prod"):
                name = "sched_update_nr_prod"
            if name in RAVG_CALL_ARGS:
                self.ravg_stub(uc, name)
                return
            if name == "__sw_hweight16":
                uc.reg_write(ARGS[0], (uc.reg_read(ARGS[0]) & 65535).bit_count())
                uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
                return
        if self.history_mode:
            name = external.get(pc)
            if pc == self.symbols.get("sched_update_nr_prod"):
                name = "sched_update_nr_prod"
            if name in HISTORY_CALL_ARGS:
                self.history_stub(uc, name)
                return
        if self.setcpu_mode and external.get(pc) in SETCPU_CALL_ARGS:
            self.setcpu_stub(uc, external[pc])
            return
        if self.enqueue_mode:
            name = external.get(pc)
            if pc == self.symbols.get("sched_update_nr_prod"):
                name = "sched_update_nr_prod"
            if name in ENQUEUE_CALL_ARGS:
                self.enqueue_stub(uc, name)
                return
        if self.misfit_mode and pc == self.symbols.get("sched_update_nr_prod"):
            self.misfit_calls.append(("sched_update_nr_prod", uc.reg_read(ARGS[0]) & 0xffffffff,
                                      uc.reg_read(ARGS[1]) & 0xffffffff))
            uc.reg_write(ARGS[0], 0)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
            return
        if self.wake_mode:
            for name in ("init_new_task_load", "nbia_wakeup_new_task"):
                if pc == self.symbols.get(name):
                    arguments = (uc.reg_read(ARGS[0]),) if name == "init_new_task_load" else (uc.reg_read(ARGS[0]), uc.reg_read(ARGS[1]))
                    self.wake_calls.append((name, arguments))
                    uc.reg_write(ARGS[0], 0)
                    uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
                    return
        if self.freq_mode and pc == self.symbols.get("update_smart_freq_capacities_one_cluster"):
            cluster = uc.reg_read(ARGS[0])
            self.freq_clusters.append(struct.unpack("<I", uc.mem_read(cluster + 0x20, 4))[0])
            uc.reg_write(ARGS[0], 0)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
            return
        if self.config_mode and pc == self.symbols.get("smart_freq_init"):
            self.config_calls.append("smart_freq_init")
            uc.reg_write(ARGS[0], 0)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
            return
        if self.init_mode:
            internal = ("createRingBuffer", "destroyRingBuffer", "nbia_start_worker", "nbia_stop_worker")
            for name in internal:
                if pc == self.symbols.get(name):
                    self.init_calls.append(name)
                    result = (0 if self.init_failure == "ring" else RING + 0xc000) if name == "createRingBuffer" else 0
                    if name == "nbia_start_worker" and self.init_failure == "worker":
                        result = 0xfffffff4
                    uc.reg_write(ARGS[0], result)
                    uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
                    return
        if pc not in external:
            return
        name = external[pc]
        args = [uc.reg_read(register) for register in ARGS]
        a, b, c = args[:3]
        if self.fit_mode and name == "uclamp_eff_value":
            self.fit_calls.append((name, b & 0xffffffff))
            result = self.fit_uclamp[b & 1]
        elif self.config_mode and name == "socinfo_get_id_string":
            result = self.config_name
        elif self.misfit_mode and name == "sched_update_nr_prod":
            self.misfit_calls.append((name, a & 0xffffffff, b & 0xffffffff))
            result = 0
        elif self.ilb_mode and name == "available_idle_cpu":
            self.ilb_calls.append(a & 0xffffffff)
            result = int(bool(self.ilb_idle & (1 << (a & 31))))
        elif self.wake_mode and name in ("__rcu_read_lock", "__rcu_read_unlock", "_raw_write_lock_irqsave",
                                         "_raw_write_unlock_irqrestore", "_raw_spin_lock", "_raw_spin_unlock"):
            self.wake_calls.append(name)
            result = 0x55 if name == "_raw_write_lock_irqsave" else 0
        elif self.config_mode and name == "strcmp":
            def read_string(pointer):
                data = bytearray()
                for offset in range(256):
                    byte = bytes(uc.mem_read(pointer + offset, 1))
                    if byte == b"\0":
                        return bytes(data)
                    data.extend(byte)
                raise ValueError("Unterminated test string")
            left, right = read_string(a), read_string(b)
            result = (left > right) - (left < right)
            result &= (1 << 64) - 1
        elif self.init_mode and name in ("kobject_create_and_add", "kobject_put", "sysfs_create_group",
                                       "tracepoint_probe_register", "tracepoint_probe_unregister",
                                       "synchronize_rcu", "synchronize_srcu"):
            self.init_calls.append(name)
            if name == "kobject_create_and_add":
                result = 0 if self.init_failure == "kobject" else RING + 0xc100
            elif name == "sysfs_create_group" and self.init_failure == "sysfs":
                result = 0xfffffff4
            elif name == "tracepoint_probe_register" and self.init_failure == (
                    "tick_hook" if b == self.symbols["safg_sau_update_tick_handler"] else "hook"):
                result = 0xffffffea
            else:
                result = 0
        elif name in ("_printk", "printk", "_printk_deferred"):
            fmt = bytearray()
            for offset in range(512):
                byte = bytes(uc.mem_read(a + offset, 1))
                if byte == b"\0":
                    break
                fmt.extend(byte)
            fmt = fmt.decode("utf-8", "replace")
            values = []
            for (width, kind), value in zip(re.findall(r"%(ll)?([dpxus])", fmt), args[1:]):
                if kind == "s":
                    data = bytearray()
                    for offset in range(64):
                        byte = bytes(uc.mem_read(value + offset, 1))
                        if byte == b"\0":
                            break
                        data.extend(byte)
                    values.append(data.decode("utf-8", "replace"))
                else:
                    values.append(value if kind == "p" or width else value & 0xffffffff)
            self.logs.append((fmt, tuple(values)))
            result = 37
        elif name in ("__kmalloc_cache_noprof", "__kmalloc_noprof", "kmalloc_trace",
                      "__kmalloc_node_noprof", "kvmalloc_node_noprof"):
            length = c if "cache" in name else a
            if self.fail_alloc:
                result = 0
            else:
                result = self.heap
                self.heap += (length + 15) & ~15
                if self.heap >= RING + 0x100000:
                    raise ValueError("Harness heap exhausted")
                uc.mem_write(result, bytes(length))
                self.allocations.append((result, length))
        elif name in ("strchr", "strnlen", "strsep"):
            start = struct.unpack("<Q", uc.mem_read(a, 8))[0] if name == "strsep" else a
            if not start:
                result = 0
            else:
                data = bytearray()
                for offset in range(min(b, 4096) if name == "strnlen" else 4096):
                    byte = bytes(uc.mem_read(start + offset, 1))
                    if byte == b"\0":
                        break
                    data.extend(byte)
                if name == "strnlen":
                    result = len(data)
                elif name == "strchr":
                    index = bytes(data).find(bytes([b & 255]))
                    result = start + index if index >= 0 else (start + len(data) if not b else 0)
                else:
                    delimiter = bytes(uc.mem_read(b, 1))
                    index = bytes(data).find(delimiter)
                    next_ptr = start + index + 1 if index >= 0 else 0
                    if index >= 0:
                        uc.mem_write(start + index, b"\0")
                    uc.mem_write(a, struct.pack("<Q", next_ptr))
                    result = start
        elif name == "scnprintf":
            fmt = bytearray()
            for offset in range(256):
                byte = bytes(uc.mem_read(c + offset, 1))
                if byte == b"\0":
                    break
                fmt.extend(byte)
            if fmt == b" %d":
                value = args[3] & 0xffffffff
                if value & 0x80000000:
                    value -= 1 << 32
                data = (" " + str(value)).encode()
            elif fmt == b"\n":
                data = b"\n"
            else:
                raise ValueError("Unsupported scnprintf format " + repr(fmt))
            data = data[:max(0, b-1)]
            if b:
                uc.mem_write(a, data + b"\0")
            result = len(data)
        elif name == "strncpy":
            data = bytes(uc.mem_read(b, c))
            data = data.split(b"\0", 1)[0]
            uc.mem_write(a, data.ljust(c, b"\0"))
            result = a
        elif name == "strnstr":
            hay = bytes(uc.mem_read(a, c)).split(b"\0", 1)[0] if c else b""
            needle = bytearray()
            for offset in range(256):
                byte = bytes(uc.mem_read(b + offset, 1))
                if byte == b"\0":
                    break
                needle.extend(byte)
            index = hay.find(needle)
            result = a + index if index >= 0 else 0
        elif name == "sched_setscheduler_nocheck":
            priority = struct.unpack("<I", uc.mem_read(c, 4))[0]
            self.scheduler_calls.append((b & 0xffffffff, priority))
            if not self.scheduler_result:
                uc.mem_write(a + 1352, struct.pack("<I", b & 0xffffffff))
            result = self.scheduler_result
        elif name == "__put_task_struct":
            result = 0
        elif name == "skip_spaces":
            result = a
            while bytes(uc.mem_read(result, 1)) in (b" ", b"\t", b"\r", b"\n", b"\v", b"\f"):
                result += 1
        elif name == "ktime_get":
            result = self.now
        elif name == "sched_clock":
            result = 123456789
        elif name == "strim":
            data = bytearray()
            for offset in range(256):
                byte = bytes(uc.mem_read(a + offset, 1))
                if byte == b"\0":
                    break
                data.extend(byte)
            start = len(data) - len(data.lstrip(b" \t\r\n\v\f"))
            end = len(data.rstrip(b" \t\r\n\v\f"))
            uc.mem_write(a + end, b"\0")
            result = a + start
        elif name == "snprintf":
            fmt = bytearray()
            for offset in range(256):
                byte = bytes(uc.mem_read(c + offset, 1))
                if byte == b"\0":
                    break
                fmt.extend(byte)
            value = args[3]
            if fmt == b"%d":
                value &= 0xffffffff
                if value & 0x80000000:
                    value -= 1 << 32
                data = str(value).encode()
            elif fmt == b"scp_data:%d.%d\n":
                values = [args[3] & 0xffffffff, args[4] & 0xffffffff]
                values = [v - (1 << 32) if v & 0x80000000 else v for v in values]
                data = ("scp_data:%d.%d\n" % tuple(values)).encode()
            elif fmt == b"[%d, %d] [%d, %d] [%d, %d] [%d, %d]\n":
                values = [r & 0xffffffff for r in args[3:8]]
                stack = uc.reg_read(arm.UC_ARM64_REG_SP)
                values.extend(struct.unpack("<I", uc.mem_read(stack + 8 * i, 4))[0] for i in range(3))
                values = [v - (1 << 32) if v & 0x80000000 else v for v in values]
                data = (" ".join("[%d, %d]" % tuple(values[i:i+2]) for i in range(0, 8, 2)) + "\n").encode()
            elif fmt.startswith(b"[%d, %d, %d, %d, %d]"):
                values = [r & 0xffffffff for r in args[3:8]]
                stack = uc.reg_read(arm.UC_ARM64_REG_SP)
                values.extend(struct.unpack("<I", uc.mem_read(stack + 8 * i, 4))[0]
                              for i in range(15))
                values = [v - (1 << 32) if v & 0x80000000 else v for v in values]
                data = (" ".join("[" + ", ".join(map(str, values[i:i+5])) + "]"
                                 for i in range(0, 20, 5)) + "\n").encode()
            elif fmt == b"%llu":
                data = str(value).encode()
            elif fmt in (b"%s", b"%s\n"):
                data = bytearray()
                for offset in range(512):
                    byte = bytes(uc.mem_read(value + offset, 1))
                    if byte == b"\0":
                        break
                    data.extend(byte)
                data = bytes(data) + (b"\n" if fmt == b"%s\n" else b"")
            else:
                raise ValueError("Unsupported snprintf format " + repr(fmt))
            if b:
                uc.mem_write(a, data[:b-1] + b"\0")
            result = len(data)
        elif name == "kthread_queue_work":
            callback = struct.unpack("<Q", uc.mem_read(b + 16, 8))[0]
            if callback == self.symbols["restore_task_to_cfs_work"]:
                pid, priority = struct.unpack("<II", uc.mem_read(b - 8, 8))
                self.queued.append(("restore", pid, priority))
            elif callback == self.symbols.get("scp_work"):
                pid = struct.unpack("<I", uc.mem_read(b - 8, 4))[0]
                self.queued.append(("scp", pid))
            else:
                pid, mask = struct.unpack("<I4xQ", uc.mem_read(b - 16, 16))
                self.queued.append((pid, mask, callback == self.symbols["nbia_affinity_ctrl_work"]))
            result = int(self.queue_success)
        elif name == "sched_set_normal":
            self.normal_calls.append((a, b & 0xffffffff))
            uc.mem_write(a + 1352, bytes(4))
            result = 0
        elif name in ("mutex_lock", "mutex_unlock", "__rcu_read_lock", "__rcu_read_unlock",
                      "_raw_spin_lock_irqsave", "_raw_spin_unlock_irqrestore"):
            result = 0
        elif name == "find_vpid":
            result = RING + 0xf500
        elif name == "get_pid_task":
            result = self.test_task
        elif name == "set_cpus_allowed_ptr":
            mask = struct.unpack("<Q", uc.mem_read(b, 8))[0]
            self.affinity_calls.append((a, mask))
            if not self.affinity_result:
                cpus = struct.unpack("<Q", uc.mem_read(a + 1376, 8))[0]
                uc.mem_write(cpus, struct.pack("<Q", mask))
            result = self.affinity_result & 0xffffffff
        elif name == "kfree":
            self.frees.append(a)
            result = 0
        elif name in ("memset", "__memset"):
            uc.mem_write(a, bytes([b & 255]) * c)
            result = a
        elif name in ("bcmp", "memcmp"):
            result = int(bytes(uc.mem_read(a, c)) != bytes(uc.mem_read(b, c)))
        elif name in ("memcpy", "__memcpy", "memmove"):
            uc.mem_write(a, bytes(uc.mem_read(b, c)))
            result = a
        else:
            raise ValueError("Unhandled external call " + name)
        uc.reg_write(ARGS[0], result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

    def call(self, name, *args):
        uc = self.uc
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x700ff000)
        uc.reg_write(arm.UC_ARM64_REG_LR, STOP)
        for index, register in enumerate(ARGS):
            uc.reg_write(register, args[index] if index < len(args) else 0)
        uc.emu_start(self.symbols[name], STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Instruction limit in " + name)
        return uc.reg_read(ARGS[0])

    def setup(self, head, tail, size, items, flags, output):
        data, counts = RING + 0x1000, RING + 0x5000
        header = struct.pack("<h6xQQiii4x", flags, data, counts, size, head, tail)
        self.uc.mem_write(RING, header + struct.pack("<11Q", *(self.symbols[n] for n in OPS)))
        self.uc.mem_write(data, b"".join(struct.pack("<4I9Q", *item) for item in items))
        self.uc.mem_write(counts, struct.pack("<" + "i" * size, *([1] * size)))
        self.uc.mem_write(OUTPUT, struct.pack("<4I9Q", *output))
        self.logs = []

    def snapshot(self, size, result, void=False):
        return (None if void else result & 0xffffffff,
                bytes(self.uc.mem_read(RING, 40)),
                bytes(self.uc.mem_read(RING + 0x1000, size * 88)),
                bytes(self.uc.mem_read(RING + 0x5000, size * 4)),
                bytes(self.uc.mem_read(OUTPUT, 88)), self.logs[:])


def boost_vectors(rng):
    for slot in range(4):
        for shift in range(10):
            for demand in (0, 1, 127, 128, 0x7fffffff, 0xffffffff):
                for threshold in (0, 1, demand, min(demand + 1, 0xffffffff)):
                    entries = [0] * 12
                    entries[slot * 3:slot * 3 + 3] = [42, threshold, shift]
                    yield 42, demand, 0, 1, 1, entries
    for _ in range(500):
        entries = sum(([rng.randrange(7), rng.randrange(1 << 32), rng.randrange(10)]
                       for _ in range(4)), [])
        yield rng.randrange(1, 7), rng.randrange(1 << 32), rng.randrange(2), rng.randrange(2), rng.randrange(2), entries


def affinity_cases(images, check, rng):
    for pid, mask, running, debug, success in itertools.product(
            (-1, 0, 1, 42), (0, 1, 0x100000001, 0xffffffff), (0, 1), (0, 1), (0, 1)):
        results = []
        for image, running_symbol in zip(images, ("kthread_running", "nbia_worker_running")):
            image.reset_heap()
            image.logs = []
            image.queue_success = bool(success)
            image.uc.mem_write(image.symbols[running_symbol], bytes([running]))
            image.uc.mem_write(image.symbols["sched_nbia_debug"], struct.pack("<I", debug))
            image.uc.mem_write(RING + 0xf100, struct.pack("<Q", mask))
            image.call("q_affinity_work", pid & 0xffffffff, RING + 0xf100)
            results.append((image.allocations[:], image.frees[:], image.queued[:], image.logs[:]))
        check("q_affinity_work", results, [pid, mask, running, debug, success])

    for mask, actual, debug, exists, user, error in itertools.product(
            (0, 1, 5, 0xffffffff), (0, 3, 0x80000000), (0, 1), (0, 1), (0, 1), (0, -22)):
        results = []
        for image in images:
            image.reset_heap()
            image.logs = []
            image.test_task = RING + 0xb000 if exists else 0
            image.affinity_result = error
            uc = image.uc
            task, cpus, saved, args = RING + 0xb000, RING + 0xf000, RING + 0xf400, RING + 0x20000
            uc.mem_write(args, struct.pack("<I4xQ", 42, mask) + bytes(40))
            uc.mem_write(task + 64, struct.pack("<I", 2))
            uc.mem_write(task + 1376, struct.pack("<QQ", cpus, saved if user else 0))
            uc.mem_write(cpus, struct.pack("<Q", actual))
            uc.mem_write(saved, bytes(8))
            uc.mem_write(image.symbols["sched_nbia_debug"], struct.pack("<I", debug))
            image.call("nbia_affinity_ctrl_work", args + 16)
            results.append((image.frees[:], image.affinity_calls[:],
                            bytes(uc.mem_read(task + 64, 4)), bytes(uc.mem_read(cpus, 8)),
                            bytes(uc.mem_read(saved, 8)), image.logs[:]))
        check("nbia_affinity_ctrl_work", results, [mask, actual, debug, exists, user, error])

    hooks = []
    for image in images:
        image.decisions = []
        def intercept(uc, pc, size, _, image=image):
            pid = uc.reg_read(ARGS[0]) & 0xffffffff
            mask = uc.reg_read(ARGS[1])
            image.decisions.append((pid, bytes(uc.mem_read(mask, 8))))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        address = image.symbols["q_affinity_work"]
        hooks.append(image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address))
    try:
        for allowed, mask in itertools.product((0, 1), (0, 1, 0xffffffff)):
            results = []
            for image in images:
                address = RING + 0xf100
                image.uc.mem_write(address, struct.pack("<I", mask))
                results.append(image.call("change_allowed", allowed, address if allowed else 0) & 0xff)
            check("change_allowed", results, [allowed, mask])
        for pid, mask, restore, exists, user, error, debug in itertools.product(
                (-1, 0, 42), (0, 1, 0x100000000, 0xffffffff),
                (0, 1), (0, 1), (0, 1), (0, -22), (0, 1)):
            results = []
            for image, offset in zip(images, (3320, 5184)):
                image.reset_heap()
                image.logs, image.decisions = [], []
                image.test_task = RING + 0xb000 if exists else 0
                image.affinity_result = error
                uc = image.uc
                task, current, cpus, saved, arg = (RING + i for i in
                    (0xb000, 0xa000, 0xf000, 0xf400, 0xf100))
                uc.mem_write(task + offset + 448, bytes(48))
                uc.mem_write(task + offset + 457, bytes([1]))
                uc.mem_write(task + offset + 464, struct.pack("<QQ", 5, 3))
                uc.mem_write(task + 64, struct.pack("<I", 2))
                uc.mem_write(task + 1376, struct.pack("<QQ", cpus, saved if user else 0))
                uc.mem_write(current + 1800, struct.pack("<I", 7))
                uc.mem_write(cpus, struct.pack("<Q", 5))
                uc.mem_write(saved, bytes(8))
                uc.mem_write(arg, struct.pack("<Q", mask))
                uc.mem_write(image.symbols["sched_nbia_debug"], struct.pack("<I", debug))
                image.call("change_affinity", pid & 0xffffffff, arg, restore)
                results.append((bytes(uc.mem_read(task + offset + 448, 48)),
                                bytes(uc.mem_read(task + 64, 4)), bytes(uc.mem_read(cpus, 8)),
                                bytes(uc.mem_read(saved, 8)), image.affinity_calls[:],
                                image.decisions[:], image.logs[:]))
            check("change_affinity", results, [pid, mask, restore, exists, user, error, debug])
        for _ in range(500):
            eligible, pinned, debug = (rng.randrange(2) for _ in range(3))
            control, actual, requested, allowed = (rng.randrange(1, 256) for _ in range(4))
            for name in ("nbia_sched_setaffinity_early", "nbia_update_cpus_allowed"):
                results = []
                for image, offset in zip(images, (3320, 5184)):
                    uc = image.uc
                    task, current = RING + 0xb000, RING + 0xa000
                    cpus, req, allow, ret = (RING + i for i in (0xf000, 0xf100, 0xf200, 0xf300))
                    uc.mem_write(task + offset, bytes(512))
                    uc.mem_write(task + offset + 456, bytes((eligible, pinned)))
                    uc.mem_write(task + offset + 464, struct.pack("<Q", control))
                    uc.mem_write(task + 1376, struct.pack("<Q", cpus))
                    uc.mem_write(task + 1800, struct.pack("<I", 42))
                    uc.mem_write(current + 1800, struct.pack("<I", 7))
                    uc.mem_write(current + 2320, b"test\0")
                    for address, value in ((cpus, actual), (req, requested), (allow, allowed)):
                        uc.mem_write(address, struct.pack("<Q", value))
                    uc.mem_write(ret, bytes(4))
                    uc.mem_write(image.symbols["sched_nbia_debug"], struct.pack("<I", debug))
                    image.logs, image.decisions = [], []
                    if name == "nbia_sched_setaffinity_early":
                        image.call(name, 0, task, req, ret)
                        result = None
                    else:
                        result = image.call(name, 0, task, allow, req, ret) & 0xffffffff
                    results.append((result, bytes(uc.mem_read(task + offset, 512)),
                                    bytes(uc.mem_read(ret, 4)), image.decisions[:], image.logs[:]))
                check(name, results, [eligible, pinned, debug, control, actual, requested, allowed])
    finally:
        for image, hook in zip(images, hooks):
            image.uc.hook_del(hook)


def control_cases(images, check):
    names = ("sched_nbia_debug", "sched_nbia_queuework_enable",
             "sched_nbia_rate_tns", "sched_nbia_rbuffer_size")
    values = (b"", b"0", b"1\n", b"2", b"-1", b"-2", b"+1junk", b"  -1 \n",
              b"nonsense", b"9999", b"10000", b"10001", b"1000000000",
              b"1000000001", b"4294967295", b"4294967296", b"999999999999999999999")
    hooks = []
    for image in images:
        for function in ("getSize", "setSize", "clear"):
            def intercept(uc, pc, size, _, image=image, function=function):
                task = uc.reg_read(ARGS[0])
                if function == "getSize":
                    result = struct.unpack("<I", uc.mem_read(task + 24, 4))[0]
                elif function == "setSize":
                    result = uc.reg_read(ARGS[1]) & 0xffffffff
                    uc.mem_write(task + 24, struct.pack("<I", result))
                else:
                    result = 0
                    uc.mem_write(task + 28, bytes(8))
                image.ring_calls.append((function, result if function == "setSize" else None))
                uc.reg_write(ARGS[0], result)
                uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
            address = image.symbols[function]
            hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))
    try:
        for name, text, present in itertools.product(names, values, (0, 1)):
            results = []
            for image in images:
                uc = image.uc
                ring, source, output = RING + 0xc000, RING + 0xf100, RING + 0xf400
                image.logs, image.ring_calls = [], []
                uc.mem_write(ring, bytes(128))
                uc.mem_write(ring + 24, struct.pack("<III", 8, 2, 4))
                for off, function in ((64, "clear"), (80, "getSize"), (88, "setSize")):
                    uc.mem_write(ring + off, struct.pack("<Q", image.symbols[function]))
                uc.mem_write(image.symbols["r_buffer"], struct.pack("<Q", ring if present else 0))
                for symbol in names[:3]:
                    uc.mem_write(image.symbols[symbol], struct.pack("<I", 7))
                uc.mem_write(source, text + b"\0" + bytes(256))
                uc.mem_write(output, bytes(256))
                result = image.call(name + "_store", 0, 0, source, len(text))
                shown = image.call(name + "_show", 0, 0, output)
                results.append((result, shown, bytes(uc.mem_read(output, 256)),
                                tuple(bytes(uc.mem_read(image.symbols[n], 4)) for n in names[:3]),
                                bytes(uc.mem_read(ring + 24, 12)), image.ring_calls[:], image.logs[:]))
            check(name + "_store_show", results, [text.decode(), present])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)


def migrate_cases(images, check):
    for up, debug, cpu in itertools.product((0, 1), (0, 1, 2), (0, 1, 7, 8, 0x7fffffff)):
        results = []
        for image in images:
            uc = image.uc
            for name, start in (("sched_early_up_migrate", 10), ("sched_early_down_migrate", 20)):
                uc.mem_write(image.symbols[name], struct.pack("<8I", *range(start, start + 8)))
            uc.mem_write(image.symbols["scp_udata"] + 0x108, bytes([debug]))
            image.logs = []
            result = image.call("get_early_" + ("up" if up else "down") + "_migrate", cpu) & 0xffffffff
            results.append((result, image.logs[:]))
        check("get_early_migrate", results, [up, debug, cpu])

    values = (b"", b"1", b"1@", b"@1", b"1@2@3", b"1@@3", b"@@", b"1@2@3@4",
              b"-1@2@3", b"1@-2", b"1@2@-3", b"+10@20@30\n", b"x@y@z",
              b" 1 @ 2 @ 3 ", b"4294967296@2@3", b"999999999999999@2@3")
    topologies = ((3, 12, 48, 192), (1, 2, 4, 8), (0, 0, 0, 0))
    for up, text, masks in itertools.product((0, 1), values, topologies):
        results = []
        for image in images:
            uc = image.uc
            head = image.symbols["cluster_head"]
            nodes = [RING + 0xd000 + 0x100 * i for i in range(4)]
            chain = [head] + nodes
            for i, node in enumerate(chain):
                uc.mem_write(node, struct.pack("<QQ", chain[(i+1) % 5], chain[(i-1) % 5]))
            for node, mask in zip(nodes, masks):
                uc.mem_write(node + 16, struct.pack("<Q", mask))
            uc.mem_write(image.symbols["num_sched_clusters"], struct.pack("<I", 4))
            for name in ("sched_early_up_migrate", "sched_early_down_migrate"):
                uc.mem_write(image.symbols[name], struct.pack("<8I", *range(8)))
            source, output = RING + 0xf100, RING + 0x80000
            uc.mem_write(source, text + b"\0" + bytes(256))
            uc.mem_write(output, bytes(4096))
            image.logs = []
            prefix = "sched_early_" + ("up" if up else "down") + "migrate"
            ret = image.call(prefix + "_store", 0, 0, source, len(text))
            shown = image.call(prefix + "_show", 0, 0, output)
            results.append((ret, shown, bytes(uc.mem_read(output, 128)),
                            bytes(uc.mem_read(image.symbols["sched_early_up_migrate"], 32)),
                            bytes(uc.mem_read(image.symbols["sched_early_down_migrate"], 32)), image.logs[:]))
        check("migrate_store_show", results, [up, text.decode(), masks])

    # Stock traps on these inputs. The candidate rejects them without writing.
    image = images[1]
    for cpu in (0xffffffff, 0x80000000):
        actual = image.call("get_early_up_migrate", cpu) & 0xffffffff
        check("migrate_candidate_safety", [0, actual], ["invalid_cpu", cpu])
    for masks in ((0x100, 0, 0, 0), (1, 2, 4, 8)):
        uc = image.uc
        head = image.symbols["cluster_head"]
        nodes = [RING + 0xd000 + 0x100 * i for i in range(4)]
        chain = [head] + nodes
        for i, node in enumerate(chain):
            uc.mem_write(node, struct.pack("<QQ", chain[(i+1) % 5], chain[(i-1) % 5]))
        for node, mask in zip(nodes, masks):
            uc.mem_write(node + 16, struct.pack("<Q", mask))
        uc.mem_write(image.symbols["num_sched_clusters"], struct.pack("<I", 5))
        address = image.symbols["sched_early_up_migrate"]
        before = struct.pack("<8I", *range(8))
        uc.mem_write(address, before)
        source = RING + 0xf100
        uc.mem_write(source, b"1@2@3\0" + bytes(256))
        result = image.call("sched_early_upmigrate_store", 0, 0, source, 5) & 0xffffffff
        actual = (result, bytes(uc.mem_read(address, 32)))
        check("migrate_candidate_safety", [((-22) & 0xffffffff, before), actual], ["topology", masks])


def restore_cases(images, check):
    for running, success, fail, debug in itertools.product((0, 1), (0, 1), (0, 1), (0, 1, 2)):
        results = []
        for image, running_symbol in zip(images, ("kthread_running", "nbia_worker_running")):
            image.reset_heap()
            image.logs = []
            image.fail_alloc = bool(fail)
            image.queue_success = bool(success)
            image.uc.mem_write(image.symbols[running_symbol], bytes([running]))
            image.uc.mem_write(image.symbols["scp_udata"] + 0x108, bytes([debug]))
            image.call("q_restore_cfs_task", 42, 120)
            results.append((image.allocations[:], image.frees[:], image.queued[:], image.logs[:]))
        if running and not success and not fail and debug == 1:
            # Stock logs success after a failed enqueue. The candidate omits that false message.
            stock_logs, candidate_logs = results[0][3], results[1][3]
            expected = len(stock_logs) == 2 and "queue work success" in stock_logs[-1][0]
            check("q_restore_log_safety", [True, expected], [running, success, fail, debug])
            results[0] = (*results[0][:3], stock_logs[:-1])
        check("q_restore_cfs_task", results, [running, success, fail, debug])

    for priority, exists, debug in itertools.product((0, 100, 101, 119, 120, 139, 140, 141, 0xffffffff),
                                                    (0, 1), (0, 1, 2)):
        results = []
        for image in images:
            image.reset_heap()
            image.logs = []
            uc = image.uc
            task, args = RING + 0xb000, RING + 0x20000
            image.test_task = task if exists else 0
            uc.mem_write(args, struct.pack("<II", 42, priority) + bytes(40))
            uc.mem_write(task + 64, struct.pack("<I", 2))
            uc.mem_write(task + 1352, struct.pack("<I", 2))
            uc.mem_write(image.symbols["scp_udata"] + 0x108, bytes([debug]))
            image.call("restore_task_to_cfs_work", args + 8)
            results.append((image.frees[:], image.normal_calls[:], bytes(uc.mem_read(task + 64, 4)),
                            bytes(uc.mem_read(task + 1352, 4)), image.logs[:]))
        check("restore_task_to_cfs_work", results, [priority, exists, debug])

    hooks = []
    for image in images:
        image.restores = []
        def intercept(uc, pc, size, _, image=image):
            image.restores.append(tuple(uc.reg_read(r) & 0xffffffff for r in ARGS[:2]))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        address = image.symbols["q_restore_cfs_task"]
        hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))
    try:
        for eligible, queued, target_policy, current_policy, debug, exists in itertools.product(
                (0, 1), (0, 1), (0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2), (0, 1)):
            results = []
            for image, offset in zip(images, (3320, 5184)):
                uc = image.uc
                current, task = RING + 0xa000, RING + 0xb000
                uc.mem_write(current + offset + 448, bytes(48))
                uc.mem_write(current + offset + 456, bytes([eligible]))
                uc.mem_write(current + offset + 480, struct.pack("<Ii", queued, 123))
                uc.mem_write(current + 1352, struct.pack("<I", current_policy))
                uc.mem_write(current + 1800, struct.pack("<I", 7))
                uc.mem_write(task + 1352, struct.pack("<I", target_policy))
                uc.mem_write(task + 1800, struct.pack("<I", 42))
                uc.mem_write(task + 2320, b"child\0")
                uc.mem_write(image.symbols["scp_udata"] + 0x108, bytes([debug]))
                image.logs, image.restores = [], []
                image.call("check_scpt_child_state", task if exists else 0)
                results.append((image.restores[:], image.logs[:]))
            check("check_scpt_child_state", results,
                  [eligible, queued, target_policy, current_policy, debug, exists])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)


def wakeup_cases(images, check, rng):
    hooks = []
    for image in images:
        image.restores = []
        def intercept(uc, pc, size, _, image=image):
            image.restores.append(tuple(uc.reg_read(r) & 0xffffffff for r in ARGS[:2]))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        address = image.symbols["q_restore_cfs_task"]
        hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))
    cases = [(eligible, queued, target_policy, current_policy, changed, pos, debug, fail)
             for eligible, queued, target_policy, current_policy, changed, pos, debug, fail
             in itertools.product((0, 1), (0, 1), (0, 1, 2, 3, 7, 8), (0, 1, 2),
                                  (0, 1), (-1, 0, 99), (0, 1), (0, 1))]
    cases.extend((rng.randrange(3), rng.randrange(3), rng.randrange(12), rng.randrange(5),
                  rng.randrange(3), rng.randrange(-1, 100), rng.randrange(3), rng.randrange(2))
                 for _ in range(300))
    try:
        for eligible, queued, policy, current_policy, changed, pos, debug, fail in cases:
            requested = rng.choice((0, 1, 128, 255, 0x1234, 0xffffffff))
            scp_debug = rng.randrange(3)
            target_eligible = rng.randrange(3)
            results = []
            for image, offset in zip(images, (3320, 5184)):
                uc = image.uc
                current, task = RING + 0xa000, RING + 0xb000
                image.reset_heap()
                image.fail_alloc = bool(fail)
                image.logs, image.restores = [], []
                uc.mem_write(current + offset + 448, bytes(48))
                uc.mem_write(task + offset + 448, bytes(48))
                uc.mem_write(current + offset + 456, bytes([eligible]))
                uc.mem_write(current + offset + 480, struct.pack("<Ii", queued, 123))
                uc.mem_write(task + offset + 456, bytes([target_eligible]))
                uc.mem_write(current + 1352, struct.pack("<I", current_policy))
                uc.mem_write(task + 1352, struct.pack("<I", policy))
                uc.mem_write(current + 1800, struct.pack("<I", 7))
                uc.mem_write(task + 1800, struct.pack("<II", 42, 51))
                uc.mem_write(task + 2320, b"child\0")
                uc.mem_write(image.symbols["prio_adj_info_data_changed"], bytes([changed]))
                uc.mem_write(image.symbols["sched_nbia_debug"], struct.pack("<I", debug))
                uc.mem_write(image.symbols["scp_udata"] + 0x108, bytes([scp_debug]))
                table = image.symbols["sched_prio_adjusted_info"]
                uc.mem_write(table, bytes(2000))
                if pos >= 0:
                    uc.mem_write(table + pos * 20, struct.pack("<5I", 51, 7, 0, 118, requested))
                image.call("nbia_wakeup_new_task", 0, task)
                results.append((image.restores[:], image.logs[:],
                                [size for _, size in image.allocations], len(image.frees)))
            check("nbia_wakeup_new_task", results,
                  [eligible, queued, policy, current_policy, changed, pos, debug, fail, requested, scp_debug, target_eligible])
        # Stock dereferences a null task when the changed flag is set.
        for image in images:
            image.uc.mem_write(image.symbols["prio_adj_info_data_changed"], b"\1")
        images[1].call("nbia_wakeup_new_task", 0, 0)
        check("wakeup_candidate_null_safety", [True, True], [])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)


def extra_sysfs_cases(images, check):
    for text in (b"", b"  -123  ", b"+42x", b"--4", b"00000001",
                 b"4294967295", b"4294967296", b"99999999999999999999", b"  + 1"):
        results = []
        for image in images:
            uc = image.uc
            addr = RING + 0xf100
            uc.mem_write(addr, text + b"\0" + bytes(256))
            value = image.call("atoi", addr) & 0xffffffff
            results.append((value, bytes(uc.mem_read(addr, len(text) + 1))))
        check("atoi", results, [text.decode()])

    hooks = []
    for image in images:
        image.changes = []
        def intercept(uc, pc, size, _, image=image):
            pid, ptr, restore = (uc.reg_read(r) for r in ARGS[:3])
            mask = struct.unpack("<Q", uc.mem_read(ptr, 8))[0]
            image.changes.append((pid & 0xffffffff, mask, restore & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        address = image.symbols["change_affinity"]
        hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))
    sequences = [
        (b"", b"no delimiter", b"1@", b"@1", b"1@256", b"-1@2",
         b"0@-1", b"0@1", b"0@0"),
        (b"42@1", b"43@128", b"42@255", b"0@42", b"0@0"),
        (b" 17 @ 3 ", b"+18@+4x", b"1@@2", b"0@17", b"0@0"),
        tuple((" %d@%d" % (i, i % 255 + 1)).encode() for i in range(1, 104)) + (b"0@0",),
    ]
    try:
        for sequence in sequences:
            results = []
            for image in images:
                uc = image.uc
                uc.mem_write(image.symbols["cmask_bundles"], bytes(800))
                uc.mem_write(image.symbols["bundles_array_index"], bytes(4))
                image.logs, image.changes = [], []
                returns = []
                for text in sequence:
                    addr = RING + 0xf100
                    uc.mem_write(addr, text + b"\0" + bytes(256))
                    returns.append(image.call("sched_affinity_ctrl_store", 0, 0, addr, len(text)) & 0xffffffff)
                out = RING + 0xf400
                uc.mem_write(out, bytes(256))
                shown = image.call("sched_affinity_ctrl_show", 0, 0, out) & 0xffffffff
                results.append((returns, shown, bytes(uc.mem_read(out, 256)), image.changes[:],
                                bytes(uc.mem_read(image.symbols["cmask_bundles"], 800)),
                                bytes(uc.mem_read(image.symbols["bundles_array_index"], 4)), image.logs[:]))
            check("affinity_sysfs_store_show", results, [len(sequence)])
        image = images[1]
        uc = image.uc
        addr = RING + 0xf100
        uc.mem_write(addr, b"1@2@3\0" + bytes(256))
        result = image.call("sched_affinity_ctrl_store", 0, 0, addr, 5) & 0xffffffff
        check("affinity_sysfs_candidate_safety", [5, result], ["extra_field"])
        uc.mem_write(image.symbols["cmask_bundles"], bytes(800))
        uc.mem_write(image.symbols["bundles_array_index"], struct.pack("<I", 0xffffffff))
        uc.mem_write(addr, b"999@1\0" + bytes(256))
        image.call("sched_affinity_ctrl_store", 0, 0, addr, 5)
        entry = struct.unpack("<IB", uc.mem_read(image.symbols["cmask_bundles"] + 95 * 8, 5))
        check("affinity_sysfs_candidate_safety", [(999, 1), entry], ["wrapped_index"])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)


def scp_config_cases(images, check):
    sequences = [
        (b"", b"no delimiter", b"0@", b"1@", b"1@0", b"1@1@worker:0:120"),
        (b"42@2@worker:1:50@render:2:99", b"43@1@main:0:130", b"0@0"),
        (b"7@10@a:0:0@b:0:99@c:0:100@d:0:140", b"7@11", b"7@-1@a:0:0"),
        (b"1@1@a:3:10", b"1@1@a:1:100", b"1@1@a:0:141", b"1@1@a:0:99"),
        (b"1@2@no-colon@a:0:1@b:0:2", b"1@2@a::1", b"1@2@:0:1",
         b"1@2@a:0:", b"1@2@a:0:1:extra", b"1@2@@a:0:1"),
        (b" 42 @ 2 @alpha:0:12@beta:2:40", b"-2@1@x:-1:0", b"abc@1@x:0:1"),
        (b"1@1@abcdefghijklmnopq:0:99", b"1@1@x:0:4294967296"),
    ]
    rng = random.Random(809)
    for _ in range(180):
        fields = [rng.choice((b"1", b"0", b"-1", b"abc", b"42")),
                  rng.choice((b"1", b"2", b"10", b"11", b"-2", b""))]
        for _ in range(rng.randrange(1, 5)):
            fields.append(rng.choice((b"", b"nocolon", b"t:0:1", b"u:1:99", b"v:2:0",
                                      b"x:3:2", b"q:0:141", b"a::1", b"a:0:1:extra")))
        sequences.append((b"@".join(fields),))
    for debug in (0, 1):
        for sequence in sequences:
            results = []
            for image in images:
                uc = image.uc
                scp = image.symbols["scp_udata"]
                uc.mem_write(scp, bytes(272))
                uc.mem_write(scp + 0xf8, struct.pack("<Q", 987654321))
                uc.mem_write(scp + 0x108, bytes([debug]))
                uc.mem_write(image.symbols["sched_nbia_class_persisted_debug"], struct.pack("<I", debug))
                image.logs = []
                returns = []
                for text in sequence:
                    addr = RING + 0xf100
                    uc.mem_write(addr, text + b"\0" + bytes(1024))
                    returns.append(image.call("sched_class_persisted_store", 0, 0, addr, len(text)) & 0xffffffff)
                out = RING + 0xf900
                uc.mem_write(out, bytes(256))
                shown = image.call("sched_class_persisted_show", 0, 0, out) & 0xffffffff
                results.append((returns, shown, bytes(uc.mem_read(out, 256)),
                                bytes(uc.mem_read(scp, 272)), image.logs[:]))
            check("scp_config_store_show", results, [debug, [x.decode() for x in sequence]])


def scp_work_cases(images, check, rng):
    for _ in range(1400):
        creator_ok, target_ok = rng.randrange(3), rng.randrange(3)
        same_group, mode = rng.randrange(2), rng.choice((0, 42, 43))
        start, token = rng.choice((0, 1, 2)), rng.choice((0, 1, 2))
        queued, policy, debug = rng.randrange(5), rng.randrange(5), rng.randrange(2)
        running, fail = rng.randrange(2), rng.randrange(2)
        results = []
        for image, offset, worker in zip(images, (3320, 5184), ("kthread_running", "nbia_worker_running")):
            uc = image.uc
            creator, task = RING + 0xa000, RING + 0xb000
            image.reset_heap()
            image.logs = []
            image.fail_alloc = bool(fail)
            image.queue_success = True
            uc.mem_write(creator + offset + 448, bytes(48))
            uc.mem_write(task + offset + 448, bytes(48))
            uc.mem_write(creator + offset + 456, bytes([creator_ok]))
            uc.mem_write(task + offset + 456, bytes([target_ok]))
            uc.mem_write(task + offset + 480, struct.pack("<IiQ", queued, 120, token))
            uc.mem_write(creator + 1804, struct.pack("<I", 42 if same_group else 43))
            uc.mem_write(task + 1800, struct.pack("<II", 77, 42))
            uc.mem_write(task + 1352, struct.pack("<I", policy))
            uc.mem_write(task + 2320, b"worker\0" + bytes(9))
            scp = image.symbols["scp_udata"]
            uc.mem_write(scp, bytes(272))
            uc.mem_write(scp, struct.pack("<I", mode))
            uc.mem_write(scp + 0x100, struct.pack("<Q", start))
            uc.mem_write(scp + 0x108, bytes([debug]))
            uc.mem_write(image.symbols[worker], bytes([running]))
            image.call("q_scp_work", creator, task)
            results.append((image.queued[:], [n for _, n in image.allocations], len(image.frees), image.logs[:]))
        check("q_scp_work", results, [creator_ok, target_ok, same_group, mode, start, token,
                                     queued, policy, debug, running, fail])

    for _ in range(1800):
        mode, queued = rng.choice((0, 42, 43)), rng.randrange(5)
        start, token = rng.choice((0, 1, 2)), rng.choice((0, 1, 2))
        policy, debug = rng.randrange(5), rng.randrange(2)
        active = rng.choice((0, 100, 123456789, 200000000))
        arrival, runtime = rng.choice((0, 123456700, 200000000)), rng.choice((0, 1000, 200000000))
        static, normal = rng.choice((90, 100, 120)), rng.choice((90, 100, 120))
        names = rng.choice(((b"worker",), (b"other",), (b"other", b"worker"), ()))
        results = []
        for image, offset in zip(images, (3320, 5184)):
            uc = image.uc
            task, args = RING + 0xb000, RING + 0x20000
            image.reset_heap()
            image.logs = []
            image.test_task = task
            uc.mem_write(args, struct.pack("<I", 77) + bytes(44))
            uc.mem_write(task + 64, struct.pack("<I", 2))
            uc.mem_write(task + 0x98, struct.pack("<ii", static, normal))
            uc.mem_write(task + 0x120, struct.pack("<Q", runtime))
            uc.mem_write(task + 0x628, struct.pack("<Q", arrival))
            uc.mem_write(task + 1352, struct.pack("<I", policy))
            uc.mem_write(task + 1800, struct.pack("<II", 77, 42))
            uc.mem_write(task + 2320, b"worker\0" + bytes(9))
            uc.mem_write(task + offset + 448, bytes(48))
            uc.mem_write(task + offset + 480, struct.pack("<IiQ", queued, 120, token))
            scp = image.symbols["scp_udata"]
            uc.mem_write(scp, bytes(272))
            uc.mem_write(scp, struct.pack("<II", mode, len(names)))
            for i, name in enumerate(names):
                uc.mem_write(scp + 8 + 24 * i, name.ljust(16, b"\0") + struct.pack("<II", 1, 50))
            uc.mem_write(scp + 0xf8, struct.pack("<QQ", active, start))
            uc.mem_write(scp + 0x108, bytes([debug]))
            image.call("scp_work", args + 8)
            results.append((bytes(uc.mem_read(task + offset + 448, 48)),
                            bytes(uc.mem_read(task + 1352, 4)),
                            bytes(uc.mem_read(task + 64, 4)), image.scheduler_calls[:],
                            len(image.frees), image.logs[:]))
        check("scp_work", results, [mode, queued, start, token, policy, debug, active, arrival,
                                    runtime, static, normal, [x.decode() for x in names]])


def scp_wakeup_safety_cases(images, check):
    for disabled in (0, 1):
        results = []
        for image, offset, worker in zip(images, (3320, 5184), ("kthread_running", "nbia_worker_running")):
            uc = image.uc
            creator, task = RING + 0xa000, RING + 0xb000
            image.reset_heap()
            image.logs = []
            uc.mem_write(creator + offset + 456, b"\x01")
            uc.mem_write(task + offset + 456, b"\x01")
            uc.mem_write(creator + 1804, struct.pack("<I", 42))
            uc.mem_write(task + 1800, struct.pack("<II", 77, 42))
            uc.mem_write(task + offset + 480, struct.pack("<IiQ", 1, 120, 0))
            uc.mem_write(task + 2320, b"worker\0" + bytes(9))
            uc.mem_write(image.symbols["scp_udata"], bytes(272))
            uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
            uc.mem_write(image.symbols[worker], b"\x01")
            image.call("nbia_android_rvh_wakeup_success", creator, task)
            results.append((image.queued[:], [n for _, n in image.allocations], len(image.frees), image.logs[:]))
        check("nbia_android_rvh_wakeup_success", results, [disabled])
    image = images[1]
    uc = image.uc
    creator, task = RING + 0xa000, RING + 0xb000
    image.reset_heap()
    image.logs = []
    image.queue_success = False
    uc.mem_write(creator + 5184 + 456, b"\x01")
    uc.mem_write(task + 5184 + 456, b"\x01")
    uc.mem_write(creator + 1804, struct.pack("<I", 42))
    uc.mem_write(task + 1800, struct.pack("<II", 77, 42))
    uc.mem_write(task + 5184 + 480, struct.pack("<IiQ", 1, 120, 0))
    uc.mem_write(task + 2320, b"worker\0" + bytes(9))
    scp = image.symbols["scp_udata"]
    uc.mem_write(scp, bytes(272))
    uc.mem_write(scp + 0x108, b"\x01")
    uc.mem_write(image.symbols["nbia_worker_running"], b"\x01")
    image.call("q_scp_work", creator, task)
    actual = (len(image.frees), ["failed!" in fmt for fmt, _ in image.logs],
              any("success!" in fmt for fmt, _ in image.logs))
    check("scp_candidate_safety", [(1, [True], False), actual], ["queue_failure"])
    image.reset_heap()
    image.logs = []
    image.test_task = task
    image.scheduler_result = 0xffffffea
    args = RING + 0x20000
    uc.mem_write(args, struct.pack("<I", 77) + bytes(44))
    uc.mem_write(task + 64, struct.pack("<I", 2))
    uc.mem_write(task + 0x98, struct.pack("<ii", 120, 120))
    uc.mem_write(task + 0x120, struct.pack("<Q", 200000000))
    uc.mem_write(task + 0x628, struct.pack("<Q", 200000000))
    uc.mem_write(task + 1352, bytes(4))
    uc.mem_write(task + 5184 + 480, struct.pack("<IiQ", 1, 120, 1))
    uc.mem_write(scp, bytes(272))
    uc.mem_write(scp, struct.pack("<II", 42, 1))
    uc.mem_write(scp + 8, b"worker".ljust(16, b"\0") + struct.pack("<II", 1, 50))
    uc.mem_write(scp + 0x100, struct.pack("<Q", 1))
    uc.mem_write(scp + 0x108, b"\x01")
    image.call("scp_work", args + 8)
    actual = (image.scheduler_calls[:], len(image.frees),
              any("set rt sched class failed!" in fmt for fmt, _ in image.logs),
              struct.unpack("<I", uc.mem_read(task + 5184 + 480, 4))[0])
    check("scp_candidate_safety", [([(1, 50)], 1, True, 1), actual], ["scheduler_rejection"])


def ravg_cases(images, check):
    hooks = []
    seen = set()
    task, rq, cycle = RING + 0x80000, RING + 0x90000, RING + 0xb2000
    for image in images:
        for name in ("update_history", "fixup_walt_sched_stats_common", "account_yields"):
            for address in image.function_addresses[name]:
                def intercept(uc, pc, size, _, image=image, name=name):
                    if image.ravg_mode:
                        image.ravg_stub(uc, name)
                hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))

        def cycle_read(uc, pc, size, _, image=image):
            image.ravg_calls.append(("cycle", tuple(uc.reg_read(r) for r in ARGS[:2])))
            uc.reg_write(ARGS[0], uc.reg_read(ARGS[1]) * 2)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

        hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, cycle_read, begin=cycle, end=cycle)))
        image.uc.mem_write(cycle - 4, struct.pack("<I", 0x1ad10dea))
        image.uc.mem_write(image.symbols["walt_get_cycle_counts_cb"], struct.pack("<Q", cycle))

    try:
        for event, mark, wall, irq, idle, queued, cpu, cycles, current in itertools.product(
                range(6), (0, 100000000, 100001000), (100001000, 105000000, 120000000, 145000000),
                (0, 1000), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1)):
            results = []
            for image in images:
                uc = image.uc
                wts, wrq = task + 0x1440, RING + 0x40000 + cpu * 0x2000
                uc.mem_write(task, bytes(0x1800))
                uc.mem_write(rq, bytes(0x1000))
                uc.mem_write(wrq, bytes(0x1000))
                uc.mem_write(RING + 0xc0000, bytes(0x1800))
                uc.mem_write(rq, struct.pack("<I", 1))
                uc.mem_write(rq + 0xe30, struct.pack("<I", cpu))
                uc.mem_write(rq + 0xd10, struct.pack("<Q", task if current else RING + 0xc0000))
                uc.mem_write(task + 0x28, struct.pack("<I", cpu))
                uc.mem_write(task + 0x90, struct.pack("<I", queued))
                uc.mem_write(task + 0x94, struct.pack("<i", 120))
                uc.mem_write(wts, struct.pack("<I", 4 if idle else 0))
                uc.mem_write(wts + 8, struct.pack("<QQ", mark, 100000000))
                uc.mem_write(wrq + 8, struct.pack("<Q", RING + 0xa1000))
                uc.mem_write(RING + 0xa1024, struct.pack("<II", 1000, 1000))
                offset = wrq - image.symbols["walt_rq"]
                uc.mem_write(image.symbols["sau_normal_util"] + 0x1000 + offset, struct.pack("<I", 1024))
                uc.mem_write(wrq + 0x40, struct.pack("<Q", 100000000))
                uc.mem_write(wrq + 0x78, struct.pack("<Q", 1024 if cpu == 0 else 512))
                uc.mem_write(wrq + 0x268, struct.pack("<Q", 100000000))
                uc.mem_write(wrq + 0x200, struct.pack("<QQ", RING + 0xb3000, RING + 0xb4000))
                uc.mem_write(RING + 0xb3000, bytes(1000))
                uc.mem_write(RING + 0xb4000, bytes(1000))
                uc.mem_write(RING + 0xf0000 + cpu * 8, struct.pack("<Q", offset))
                for name, value in (("sched_ravg_window", 20000000), ("walt_scale_demand_divisor", 19531),
                                    ("use_cycle_counter", cycles), ("pipeline_nr", 0), ("sysctl_walt_features", 0),
                                    ("sysctl_panic_on_walt_bug", 0), ("in_sched_bug", 0),
                                    ("sched_load_granule", 20000), ("boost_policy", 0), ("num_sched_clusters", 1)):
                    uc.mem_write(image.symbols[name], struct.pack("<I", value))
                image.ravg_mode, image.ravg_calls = True, []
                image.call("walt_update_task_ravg", task, rq, event, wall, irq)
                seen.update(name for name, _ in image.ravg_calls)
                results.append((bytes(uc.mem_read(wts, 512)), bytes(uc.mem_read(wrq, 0x298)),
                                bytes(uc.mem_read(RING + 0xb3000, 1000)),
                                bytes(uc.mem_read(RING + 0xb4000, 1000)), image.ravg_calls[:]))
                image.ravg_mode = False
            check("walt_update_task_ravg", results, [event, mark, wall, irq, idle, queued, cpu, cycles, current])
        if not {"update_history", "account_yields", "fixup_walt_sched_stats_common", "cycle"} <= seen:
            raise ValueError("Missing WALT accounting paths")
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)
        for image in images:
            image.ravg_mode = False


def history_cases(images, check):
    hooks = []
    for image in images:
        for name in ("nbia_task_demand_boost", "fixup_walt_sched_stats_common"):
            for address in image.function_addresses[name]:
                def intercept(uc, pc, size, _, image=image, name=name):
                    if image.history_mode:
                        image.history_stub(uc, name)
                hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))
    try:
        for policy, runtime, samples, idle, prio, queued, boost in itertools.product(
                range(5), (0, 1, 1000, 512000, 20000000), (-1, 0, 1, 3, 6),
                (0, 1), (50, 120), (0, 1), (0, 128)):
            results = []
            for image in images:
                uc = image.uc
                task, rq = RING + 0x80000, RING + 0x90000
                wts = task + 0x1440
                uc.mem_write(task, bytes(0x1800))
                uc.mem_write(rq, bytes(0x1000))
                uc.mem_write(task + 0x90, struct.pack("<I", queued))
                uc.mem_write(task + 0x94, struct.pack("<i", prio))
                uc.mem_write(wts, struct.pack("<I", 4 if idle else 0))
                uc.mem_write(wts + 0x24, struct.pack("<5I", 1000, 2000, 3000, 4000, 5000))
                uc.mem_write(wts + 0x38, struct.pack("<5H", 1, 2, 3, 4, 5))
                uc.mem_write(wts + 0x14c, struct.pack("<I", 2))
                uc.mem_write(rq + 0xd40, struct.pack("<I", 4))
                offset = RING + 0x40000 - image.symbols["walt_rq"]
                uc.mem_write(RING + 0xf0000, struct.pack("<Q", offset))
                wrq = image.symbols["walt_rq"] + offset
                uc.mem_write(wrq, bytes(0x298))
                uc.mem_write(wrq + 8, struct.pack("<Q", RING + 0xa1000))
                uc.mem_write(RING + 0xa1020, bytes(4))
                uc.mem_write(RING + 0xa1278, struct.pack("<Q", 1024))
                uc.mem_write(image.symbols["cpu_array"], struct.pack("<Q", RING + 0xb0000))
                uc.mem_write(RING + 0xb0000, struct.pack("<Q", RING + 0xb1000))
                uc.mem_write(RING + 0xb1000, struct.pack("<Q", 1))
                uc.mem_write(image.symbols["big_task_pid"] + offset, bytes(4))
                for name, value in (("num_sched_clusters", 1), ("max_possible_cluster_id", 0),
                                    ("walt_scale_demand_divisor", 1000),
                                    ("sysctl_sched_window_stats_policy", policy), ("sysctl_walt_features", 0),
                                    ("sched_boost_type", 0), ("pipeline_nr", 1),
                                    ("sysctl_sched_min_task_util_for_colocation", 100),
                                    ("sysctl_sched_task_unfilter_period", 200), ("in_sched_bug", 0)):
                    uc.mem_write(image.symbols[name], struct.pack("<I", value))
                image.history_mode, image.history_boost, image.history_calls = True, boost, []
                image.call("update_history", rq, task, runtime, samples & 0xffffffff, 0)
                results.append((bytes(uc.mem_read(wts, 512)), bytes(uc.mem_read(wrq, 0x298)),
                                image.history_calls[:]))
                image.history_mode = False
            check("update_history", results, [policy, runtime, samples, idle, prio, queued, boost])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)
        for image in images:
            image.history_mode = False


def set_task_cpu_cases(images, check, verify_lookups=True):
    hooks = []
    task, mask, compat_mask, cycle = RING + 0x80000, RING + 0xa0000, RING + 0xb1000, RING + 0xb2000
    for image in images:
        for name in ("walt_update_task_ravg", "update_cluster_load_subtractions"):
            for address in image.function_addresses[name]:
                def intercept(uc, pc, size, _, image=image, name=name):
                    if image.setcpu_mode:
                        image.setcpu_stub(uc, name)
                hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))

        def cycle_read(uc, pc, size, _, image=image):
            image.setcpu_stub(uc, "cycle")
        hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, cycle_read, begin=cycle, end=cycle)))
        image.uc.mem_write(cycle - 4, struct.pack("<I", 0x1ad10dea))
        image.uc.mem_write(image.symbols["walt_get_cycle_counts_cb"], struct.pack("<Q", cycle))
    try:
        for disabled, state, old, new, affinity, compat, allowed, execve, pending, debug in itertools.product(
                (0, 1), (0, 512), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1, 2), (0, 1), (0, 1), (0, 1)):
            results = []
            for image in images:
                uc = image.uc
                wts = task + 0x1440
                uc.mem_write(task, bytes(0x1800))
                uc.mem_write(task, struct.pack("<Q", (1 << 22) if compat else 0))
                uc.mem_write(task + 0x28, struct.pack("<II", old, state))
                uc.mem_write(task + 0x6c0, struct.pack("<H", 4 if execve else 0))
                uc.mem_write(task + 0x560, struct.pack("<Q", mask))
                uc.mem_write(mask, struct.pack("<Q", 3 if affinity else 1 << old))
                uc.mem_write(compat_mask, struct.pack("<Q", (0, 1 << old, 3)[allowed]))
                uc.mem_write(wts + 0x168, bytes([pending]))
                uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
                for name in ("in_sched_bug", "boost_policy"):
                    uc.mem_write(image.symbols[name], bytes(4))
                uc.mem_write(image.symbols["sysctl_panic_on_walt_bug"], struct.pack("<I", 0x4544de10 if debug else 0))
                for cpu in range(2):
                    offset = RING + 0x40000 + cpu * 0x2000 - image.symbols["walt_rq"]
                    uc.mem_write(RING + 0xf0000 + cpu * 8, struct.pack("<Q", offset))
                    wrq = image.symbols["walt_rq"] + offset
                    uc.mem_write(wrq, bytes(0x298))
                    uc.mem_write(wrq + 0x10000, bytes(0x1000))
                    uc.mem_write(wrq + 0x10000 + 0xe30, struct.pack("<I", cpu))
                image.setcpu_mode, image.setcpu_calls = True, []
                image.call("android_rvh_set_task_cpu", 0, task, new)
                lookups = int(not disabled and compat and not execve)
                if lookups and debug and not ((0, 1 << old, 3)[allowed] & (1 << new)):
                    lookups += 1
                if verify_lookups and image.setcpu_calls.count(("system_32bit_el0_cpumask", ())) != lookups:
                    raise ValueError("Unexpected compatibility mask lookup")
                results.append((bytes(uc.mem_read(wts, 512)), image.setcpu_calls[:]))
                image.setcpu_mode = False
            check("android_rvh_set_task_cpu", results,
                  [disabled, state, old, new, affinity, compat, allowed, execve, pending, debug])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)
        for image in images:
            image.setcpu_mode = False


def enqueue_cases(images, check):
    hooks = []
    for image in images:
        for name in ENQUEUE_CALL_ARGS:
            if name == "sched_update_nr_prod":
                continue
            for address in image.function_addresses.get(name, []):
                def intercept(uc, pc, size, _, image=image, name=name):
                    if image.enqueue_mode:
                        image.enqueue_stub(uc, name)
                hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))
    try:
        for disabled, delayed, flags, previous, migration, prio, fits, cpu, clusters, big_pid in itertools.product(
                (0, 1), (0, 1), (0, 1, 512, 513), (0, 1), (0, 1), (50, 120), (0, 1), (0, 1), (0, 2), (0, 42, 77)):
            results = []
            for image in images:
                uc = image.uc
                task, rq, mask = RING + 0x80000, RING + 0x90000, RING + 0xa0000
                wts = task + 0x1440
                uc.mem_write(task, bytes(0x1800))
                uc.mem_write(rq, bytes(0x1000))
                uc.mem_write(task + 0x28, struct.pack("<I", cpu))
                uc.mem_write(task + 0x94, struct.pack("<i", prio))
                uc.mem_write(task + 0x708, struct.pack("<i", 42))
                uc.mem_write(task + 0x111, bytes([delayed]))
                uc.mem_write(task + 0x560, struct.pack("<Q", mask))
                uc.mem_write(mask, struct.pack("<Q", 1 << cpu))
                uc.mem_write(wts + 0x114, struct.pack("<I", previous))
                uc.mem_write(wts + 0x168, bytes([migration]))
                uc.mem_write(rq + 0xe30, struct.pack("<I", cpu))
                uc.mem_write(rq + 0xd40, struct.pack("<I", 4))
                uc.mem_write(rq + 0xd48, struct.pack("<Q", 777))
                uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
                for name in ("debugfs_walt_features", "in_sched_bug", "sysctl_panic_on_walt_bug"):
                    uc.mem_write(image.symbols[name], bytes(4))
                offset = RING + 0x40000 + cpu * 0x2000 - image.symbols["walt_rq"]
                uc.mem_write(RING + 0xf0000 + cpu * 8, struct.pack("<Q", offset))
                wrq = image.symbols["walt_rq"] + offset
                uc.mem_write(image.symbols["num_sched_clusters"], struct.pack("<I", clusters))
                uc.mem_write(image.symbols["max_possible_cluster_id"], struct.pack("<I", 1))
                outer, masks = RING + 0xb0000, RING + 0xb1000
                uc.mem_write(image.symbols["cpu_array"], struct.pack("<Q", outer))
                uc.mem_write(outer, struct.pack("<Q", masks))
                uc.mem_write(masks, struct.pack("<Q", 1))
                cluster = RING + 0xa1000 + cpu * 0x400
                uc.mem_write(cluster + 0x20, struct.pack("<I", cpu))
                uc.mem_write(wrq, bytes(0x298))
                uc.mem_write(wrq + 8, struct.pack("<Q", cluster))
                uc.mem_write(image.symbols["big_task_pid"] + offset, struct.pack("<i", big_pid))
                uc.mem_write(wrq + 0x268, struct.pack("<Q", 555))
                uc.mem_write(wrq + 0x1000, struct.pack("<Q", 1024))
                uc.mem_write(image.symbols["wakeup_ctr"] + offset, bytes(4))
                uc.mem_write(image.symbols["waltgov_cb_data"] + offset, bytes(8))
                image.enqueue_mode, image.enqueue_fits, image.enqueue_calls = True, fits, []
                image.call("android_rvh_enqueue_task", 0, rq, task, flags)
                if not disabled and (not delayed or flags & 512) and clusters == 2 and cpu == 1 and not fits:
                    expected = 42 if big_pid in (0, 42) else -1
                    actual = struct.unpack("<i", uc.mem_read(image.symbols["big_task_pid"] + offset, 4))[0]
                    if actual != expected:
                        raise ValueError("Big task PID path was not exercised")
                results.append((bytes(uc.mem_read(wts, 512)), bytes(uc.mem_read(wrq, 0x298)),
                                bytes(uc.mem_read(image.symbols["wakeup_ctr"] + offset, 4)),
                                bytes(uc.mem_read(image.symbols["big_task_pid"] + offset, 4)),
                                image.enqueue_calls[:]))
                image.enqueue_mode = False
            check("android_rvh_enqueue_task", results,
                  [disabled, delayed, flags, previous, migration, prio, fits, cpu, clusters, big_pid])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)
        for image in images:
            image.enqueue_mode = False


def task_fits_max_cases(images, check):
    hooks = []
    originals = []
    task, mask_ptr, signal = RING + 0x80000, RING + 0xa0000, RING + 0xb0000

    for image in images:
        addresses = image.function_addresses["task_fits_max"]
        if len(addresses) != 2:
            raise ValueError("Expected two task_fits_max implementations")
        originals.append(image.symbols["task_fits_max"])

        for name in ("pipeline_fits_smaller_cpus", "walt_should_kick_upmigrate"):
            def intercept(uc, pc, size, _, image=image, name=name):
                if not image.fit_mode:
                    return
                image.fit_calls.append((name, uc.reg_read(ARGS[0]),
                                       uc.reg_read(ARGS[1]) & 0xffffffff
                                       if name == "walt_should_kick_upmigrate" else 0))
                value = image.fit_pipeline if name == "pipeline_fits_smaller_cpus" else image.fit_kick
                uc.reg_write(ARGS[0], value & ((1 << 64) - 1))
                uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

            for address in image.function_addresses[name]:
                hooks.append((image, image.uc.hook_add(UC_HOOK_CODE, intercept, begin=address, end=address)))

        uc = image.uc
        uc.mem_write(task, bytes(0x1800))
        uc.mem_write(signal, bytes(32))
        uc.mem_write(task + 0x560, struct.pack("<Q", mask_ptr))
        uc.mem_write(task + 0xb38, struct.pack("<Q", signal))
        uc.mem_write(image.stubs["__cpu_possible_mask"], struct.pack("<I", 7))
        for name, value in (("max_possible_cluster_id", 2), ("min_possible_cluster_id", 0),
                            ("soc_flags", 0), ("use_cgroup_margin", 0), ("boost_policy", 0)):
            uc.mem_write(image.symbols[name], struct.pack("<I", value))
        for cpu in range(3):
            offset = RING + 0x40000 + cpu * 0x2000 - image.symbols["walt_rq"]
            cluster = RING + 0xa1000 + cpu * 0x400
            uc.mem_write(RING + 0xf0000 + cpu * 8, struct.pack("<Q", offset))
            uc.mem_write(RING + 0x40000 + cpu * 0x2000 + 8, struct.pack("<Q", cluster))
            uc.mem_write(cluster + 0x18, struct.pack("<II", 1 << cpu, cpu))
            uc.mem_write(cluster + 0x278, struct.pack("<Q", 1000))
        for name in ("sched_capacity_margin_up", "sched_capacity_margin_down"):
            uc.mem_write(image.symbols[name], struct.pack("<16I", *([1024] * 16)))

    try:
        for cpu, mask, pipeline, kick, prio, util, clamp, halt in itertools.product(
                range(3), (1, 2, 4, 3, 7), (-1, 0, 1), (0, 1), (100, 124),
                (0, 512, 1024, 1500), ((0, 0), (512, 1024)), (0, 2)):
            results = []
            for image in images:
                uc = image.uc
                uc.mem_write(mask_ptr, struct.pack("<Q", mask))
                uc.mem_write(task + 0x94, struct.pack("<i", prio))
                uc.mem_write(task + 0x28, struct.pack("<I", cpu))
                uc.mem_write(task + 0x1440 + 0x9e, struct.pack("<H", util))
                uc.mem_write(image.symbols["__cpu_partial_halt_mask"], struct.pack("<Q", halt))
                image.fit_mode = True
                image.fit_pipeline, image.fit_kick, image.fit_uclamp = pipeline, kick, clamp
                variants = []
                for address in image.function_addresses["task_fits_max"]:
                    image.symbols["task_fits_max"] = address
                    image.fit_calls = []
                    result = image.call("task_fits_max", task, cpu)
                    variants.append((result & 0xffffffff, image.fit_calls[:]))
                results.append(variants)
                image.fit_mode = False
            check("task_fits_max", results, [cpu, mask, pipeline, kick, prio, util, clamp, halt])
    finally:
        for image, hook in hooks:
            image.uc.hook_del(hook)
        for image, address in zip(images, originals):
            image.symbols["task_fits_max"] = address
            image.fit_mode = False


def misfit_status_cases(images, check):
    hooks = []
    for image in images:
        # The hook calls one of two local task_fits_max implementations.
        call = image.symbols["android_rvh_update_misfit_status"] + 0x74
        instruction = struct.unpack("<I", image.uc.mem_read(call, 4))[0]
        if instruction >> 26 != 0x25:
            raise ValueError("Expected BL to task_fits_max")
        delta = instruction & 0x3ffffff
        if delta & (1 << 25):
            delta -= 1 << 26
        target = call + 4 * delta
        if target not in image.function_addresses["task_fits_max"]:
            raise ValueError("Unexpected misfit call target")

        def intercept(uc, pc, size, _, image=image):
            if not image.misfit_mode:
                return
            image.misfit_calls.append(("task_fits_max", uc.reg_read(ARGS[0]),
                                       uc.reg_read(ARGS[1]) & 0xffffffff))
            uc.reg_write(ARGS[0], int(image.misfit_fits))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

        hooks.append(image.uc.hook_add(UC_HOOK_CODE, intercept, begin=target, end=target))
    try:
        for disabled, present, old, fits, util, cpu in itertools.product(
                (0, 1), (0, 1), (0, 1), (0, 1), (0, 1, 512, 1024), (0, 7)):
            results = []
            for image in images:
                uc = image.uc
                image.misfit_mode, image.misfit_fits, image.misfit_calls = True, fits, []
                task, rq, output = RING + 0x80000, RING + 0x90000, RING + 0xf8000
                wts = task + 0x1440
                offset = RING + 0x40000 + cpu * 0x2000 - image.symbols["walt_rq"]
                wrq = image.symbols["walt_rq"] + offset
                uc.mem_write(RING + 0xf0000 + cpu * 8, struct.pack("<Q", offset))
                uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
                uc.mem_write(rq + 0xe30, struct.pack("<I", cpu))
                uc.mem_write(rq + 0xdf0, struct.pack("<Q", 123))
                uc.mem_write(wts + 0xbd, bytes([old]))
                uc.mem_write(wts + 0x9e, struct.pack("<H", util))
                uc.mem_write(wrq + 0x18, struct.pack("<i", 2))
                uc.mem_write(output, b"\1")
                image.call("android_rvh_update_misfit_status", 0, task if present else 0, rq, output)
                results.append((bytes(uc.mem_read(output, 1)), bytes(uc.mem_read(rq + 0xdf0, 8)),
                                bytes(uc.mem_read(wts + 0xbd, 1)), bytes(uc.mem_read(wrq + 0x18, 4)),
                                image.misfit_calls[:]))
                image.misfit_mode = False
            check("android_rvh_update_misfit_status", results, [disabled, present, old, fits, util, cpu])
    finally:
        for image, hook in zip(images, hooks):
            image.uc.hook_del(hook)


def ilb_selection_cases(images, check, rng):
    for _ in range(2000):
        clusters = rng.randrange(1, 5)
        masks = [0] * clusters
        for cpu in range(8):
            masks[rng.randrange(clusters)] |= 1 << cpu
        disabled, current = rng.randrange(2), rng.randrange(8)
        nohz, idle, online = (rng.randrange(256) for _ in range(3))
        results = []
        for image in images:
            uc = image.uc
            image.ilb_mode, image.ilb_idle, image.ilb_calls = True, idle, []
            uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
            uc.mem_write(image.symbols["num_sched_clusters"], struct.pack("<I", clusters))
            uc.mem_write(image.stubs["nr_cpu_ids"], struct.pack("<I", 8))
            uc.mem_write(image.stubs["__cpu_online_mask"], struct.pack("<Q", online))
            uc.mem_write(RING + 0xa000 + 0x28, struct.pack("<I", current))
            array, row, mask, output = RING + 0x60000, RING + 0x61000, RING + 0xf7000, RING + 0xf8000
            uc.mem_write(image.symbols["cpu_array"], struct.pack("<Q", array))
            uc.mem_write(array, struct.pack("<Q", row))
            uc.mem_write(row, struct.pack("<" + "Q" * clusters, *masks))
            uc.mem_write(mask, struct.pack("<Q", nohz))
            uc.mem_write(output, struct.pack("<I", 0x12345678))
            image.call("walt_find_new_ilb", 0, mask, output)
            results.append((bytes(uc.mem_read(output, 4)), image.ilb_calls[:]))
            image.ilb_mode = False
        check("walt_find_new_ilb", results, [masks, disabled, current, nohz, idle, online])


def duplicate_task_clear_cases(images, check):
    for initial_task, fill in itertools.product((False, True), (0, 0x55, 0xff)):
        results = []
        for image in images:
            uc = image.uc
            task = RING + (0xd0000 if initial_task else 0xc0000)
            data = RING + 0xd8000 if initial_task else task + 0x1440
            uc.mem_write(data, bytes([fill]) * 512)
            image.call("android_vh_dup_task_struct", 0, task, 0)
            results.append(bytes(uc.mem_read(data, 512)))
        check("android_vh_dup_task_struct", results, [initial_task, fill])


def walt_wakeup_hook_cases(images, check):
    for disabled, has_group, enabled, attached in itertools.product((0, 1), repeat=4):
        results = []
        for image in images:
            uc = image.uc
            image.wake_mode = True
            image.wake_calls = []
            task, signal, group = RING + 0x80000, RING + 0x84000, RING + 0x88000
            uc.mem_write(task, bytes(0x3000))
            uc.mem_write(signal, bytes(0x100))
            uc.mem_write(group, bytes(0x400))
            uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
            uc.mem_write(task + 0xb38, struct.pack("<Q", signal))
            uc.mem_write(signal + 8, struct.pack("<Q", group if has_group else 0))
            uc.mem_write(image.symbols["related_thread_groups"] + 8, struct.pack("<Q", group))
            uc.mem_write(group + 0x268, bytes([enabled]))
            uc.mem_write(task + 0x1440 + 0xf0, struct.pack("<Q", group if attached else 0))
            uc.mem_write(group + 8, struct.pack("<QQ", group + 8, group + 8))
            image.call("android_rvh_wake_up_new_task", 0, task)
            results.append((image.wake_calls[:], bytes(uc.mem_read(task + 0x1440 + 0xf0, 24)),
                            bytes(uc.mem_read(group + 8, 16))))
            image.wake_mode = False
        check("android_rvh_wake_up_new_task", results, [disabled, has_group, enabled, attached])


def smart_frequency_init_cases(images, check):
    names = ("SUN", "SUNP", "CANOE", "ALOR_INTERPOSER", "ALOR", "PINEAPPLE",
             "TUNA", "KERA", "UNKNOWN", "", None)
    globals_ = ["default_freq_config", "freq_cap", "smart_freq_init_done"] + [
        "sysctl_ipc_" + kind + "_cluster" + str(index)
        for kind in ("levels", "freq_levels") for index in range(4)]
    for name, count, reverse in itertools.product(names, range(5), (False, True)):
        results = []
        for image in images:
            uc = image.uc
            image.config_mode = True
            image.freq_mode = True
            image.freq_clusters = []
            for key in globals_:
                uc.mem_write(image.symbols[key], bytes([0xa5]) * image.function_sizes[key])
            head = image.symbols["cluster_head"]
            order = list(range(count))
            if reverse:
                order.reverse()
            bases = [RING + 0x70000 + index * 0x4000 for index in order]
            nodes = [base + 8 for base in bases]
            uc.mem_write(head, struct.pack("<QQ", nodes[0] if nodes else head,
                                           nodes[-1] if nodes else head))
            for index, (base, node) in enumerate(zip(bases, nodes)):
                uc.mem_write(base, bytes(0x300))
                uc.mem_write(node, struct.pack("<QQ", nodes[index + 1] if index + 1 < count else head,
                                               nodes[index - 1] if index else head))
                uc.mem_write(base + 0x20, struct.pack("<I", order[index]))
            if name is None:
                name_ptr = 0
            else:
                name_ptr = RING + 0xf6000
                uc.mem_write(name_ptr, name.encode() + b"\0")
            image.call("smart_freq_init", name_ptr)
            default = image.symbols["default_freq_config"]
            pointers = [struct.unpack("<Q", uc.mem_read(base + 0x1e0, 8))[0] - default for base in bases]
            results.append(([bytes(uc.mem_read(image.symbols[key], image.function_sizes[key]))
                             for key in globals_], pointers, image.freq_clusters[:]))
            image.freq_mode = False
            image.config_mode = False
        check("smart_freq_init", results, [name, count, reverse])


def walt_config_cases(images, check):
    # Names of writable objects referenced by walt_config in the stock ELF.
    # Pointer inputs and the separately stubbed smart_freq_init are excluded.
    globals_ = """asym_cap_sibling_cpus freq_cap gold_cluster_id high_perf_cluster_freq_cap
        load_sync_high_pct load_sync_high_pct_60fps load_sync_low_pct load_sync_low_pct_60fps
        load_sync_util_thres load_sync_util_thres_60fps oscillate_period_ns pipeline_swap_util_th
        pipeline_sync_cpus prime_cluster_id sched_load_granule sched_ravg_window
        smart_freq_legacy_reason_hyst_ms soc_flags soc_sched_lib_name_capacity storage_boost_cpus
        sysctl_cluster01_load_sync sysctl_cluster01_load_sync_60fps sysctl_cluster10_load_sync
        sysctl_cluster10_load_sync_60fps sysctl_em_inflate_pct sysctl_em_inflate_thres
        sysctl_freq_cap sysctl_input_boost_freq sysctl_input_boost_ms sysctl_max_freq_partial_halt
        sysctl_panic_on_walt_bug sysctl_sched_capacity_margin_dn_pct sysctl_sched_capacity_margin_up_pct
        sysctl_sched_cluster_util_thres_pct sysctl_sched_cluster_util_thres_pct_clust
        sysctl_sched_coloc_busy_hyst_cpu sysctl_sched_coloc_busy_hyst_cpu_busy_pct
        sysctl_sched_coloc_busy_hyst_enable_cpus sysctl_sched_coloc_busy_hyst_max_ms
        sysctl_sched_early_down sysctl_sched_early_up sysctl_sched_group_downmigrate_pct
        sysctl_sched_group_upmigrate_pct sysctl_sched_hyst_min_coloc_ns sysctl_sched_idle_enough
        sysctl_sched_idle_enough_clust sysctl_sched_lrpb_active_ms sysctl_sched_many_wakeup_threshold
        sysctl_sched_min_task_util_for_boost sysctl_sched_min_task_util_for_colocation
        sysctl_sched_min_task_util_for_uclamp sysctl_sched_ravg_window_nr_ticks
        sysctl_sched_skip_sp_newly_idle_lb sysctl_sched_suppress_region2 sysctl_sched_sync_hint_enable
        sysctl_sched_task_unfilter_period sysctl_sched_util_busy_hyst_cpu sysctl_sched_util_busy_hyst_cpu_util
        sysctl_sched_util_busy_hyst_enable_cpus sysctl_sched_window_stats_policy sysctl_topapp_weight_pct
        sysctl_walt_features sysctl_walt_rtg_cfs_boost_prio trailblazer_floor_freq""".split()
    names = ("SUN", "SUNP", "CANOE", "ALOR_INTERPOSER", "ALOR", "PINEAPPLE",
             "TUNA", "KERA", "UNKNOWN", "", None)
    for name, clusters in itertools.product(names, range(1, 5)):
        for operation in ("early_walt_config", "walt_config"):
            if name is None and operation == "early_walt_config":
                continue  # Stock early initialization dereferences the name.
            results = []
            for image in images:
                uc = image.uc
                image.config_mode = True
                image.config_name = RING + 0xf6000 if name is not None else 0
                if name is not None:
                    uc.mem_write(image.config_name, name.encode() + b"\0")
                image.config_calls = []
                objects = globals_ if operation == "walt_config" else [
                    "soc_cluster_freq_table", "soc_cluster_freq_table_size"]
                for key in objects:
                    uc.mem_write(image.symbols[key], bytes([0xa5]) * image.function_sizes[key])
                if operation == "walt_config":
                    uc.mem_write(image.symbols["num_sched_clusters"], struct.pack("<I", clusters))
                    uc.mem_write(image.stubs["__cpu_possible_mask"], struct.pack("<Q", 255))
                    array, row = RING + 0x60000, RING + 0x61000
                    uc.mem_write(image.symbols["cpu_array"], struct.pack("<Q", array))
                    uc.mem_write(array, struct.pack("<Q", row))
                    for index, mask in enumerate((3, 12, 48, 192)):
                        uc.mem_write(row + index * 8, struct.pack("<Q", mask))
                image.call(operation)
                results.append(([bytes(uc.mem_read(image.symbols[key], image.function_sizes[key]))
                                 for key in objects], image.config_calls[:]))
                image.config_mode = False
            check(operation, results, [name, clusters])


def walt_frequency_cases(images, check, rng):
    for _ in range(2500):
        cpu = rng.randrange(8)
        util = rng.choice((0, 1, 127, 256, 512, 1023, 1024, 1025, (1 << 64) - 1))
        cap = rng.choice((0, 1, 256, 512, 1024, 2048))
        enabled, policy = rng.randrange(2), rng.choice((1, 3, 4, 5, 6))
        normal, stall = rng.randrange(2048), rng.randrange(2048)
        maximum = rng.choice((0, 300000, 1000000, 3200000, 0xffffffff))
        zones = [(rng.choice((-2, -1, 0, 128, 256, 512, 768, 1024, 2048)),
                  rng.choice((-1, 0, 100, 500, 1000, 0x7fffffff))) for _ in range(10)]
        mode = rng.randrange(3)
        results = []
        for image in images:
            uc = image.uc
            for name, value in (("safg_enable", enabled), ("safg_policy", policy),
                                ("safg_reduce_pct", 90), ("safg_reduce_maxutil_pct", 100)):
                uc.mem_write(image.symbols[name], struct.pack("<I", value))
            base = image.symbols["sau_normal_util"]
            for index in range(8):
                off = RING + 0x40000 + index * 0x2000 - base
                uc.mem_write(RING + 0xf0000 + index * 8, struct.pack("<Q", off))
            off = struct.unpack("<Q", uc.mem_read(RING + 0xf0000 + cpu * 8, 8))[0]
            uc.mem_write(base + off, struct.pack("<Q", normal))
            uc.mem_write(image.symbols["sau_stall_util"] + off, struct.pack("<Q", stall))
            if "nr_cpu_ids" in image.stubs:
                uc.mem_write(image.stubs["nr_cpu_ids"], struct.pack("<I", 32))
            gov, freq = RING + 0xc000, RING + 0xd000
            uc.mem_write(gov, bytes(160))
            uc.mem_write(gov, struct.pack("<Q", freq))
            uc.mem_write(freq + 40, struct.pack("<I", maximum))
            for index, (threshold, factor) in enumerate(zones):
                uc.mem_write(gov + 72 + index * 8, struct.pack("<ii", threshold, factor))
            uc.mem_write(image.symbols["waltgov_cpu"] + off + 8,
                         struct.pack("<Q", 0 if mode == 2 else gov))
            result = image.call("walt_map_util_freq", util, gov if mode == 0 else 0, cap, cpu)
            results.append(result)
        check("walt_map_util_freq", results, [cpu, util, cap, enabled, policy, normal, stall, maximum, mode, zones])
    image = images[1]
    image.uc.mem_write(image.symbols["safg_enable"], bytes(4))
    for cpu in (32, 0xffffffff):
        result = image.call("walt_map_util_freq", 100, 0, 100, cpu)
        check("walt_frequency_candidate_safety", [0, result], [cpu])
    gov = RING + 0xc000
    image.uc.mem_write(gov, bytes(8))
    result = image.call("walt_map_util_freq", 100, gov, 100, 0)
    check("walt_frequency_candidate_safety", [0, result], ["null_policy"])


def safg_tick_cases(images, check, rng):
    for image in images:
        image.enable_counter_simulation()
    for _ in range(2500):
        cpu = rng.randrange(8)
        enabled = rng.choice((0, 1, 1, 1))
        last = rng.choice((0, 100, 9000000, 100000000))
        elapsed = rng.choice((0, 1, 7999999, 8000000, 8000001, 16000000, 100000000))
        capacity = rng.choice((0, 256, 512, 768, 1024))
        scale = rng.choice((0, 512, 768, 1024))
        freq = rng.choice((0, 300000, 1000000, 2400000, 3200000))
        counters = [rng.randrange(1 << 35) for _ in range(4)]
        previous = [rng.randrange(1 << 35) for _ in range(4)]
        old_delta = [rng.randrange(1 << 32) for _ in range(4)]
        old_util = [rng.randrange(2048), rng.randrange(2048)]
        results = []
        for image in images:
            uc = image.uc
            image.now, image.amu_values, image.amu_reads = last + elapsed, counters, 0
            image.amu_supported = True
            uc.mem_write(RING + 0xa000 + 40, struct.pack("<I", cpu))
            if "nr_cpu_ids" in image.stubs:
                uc.mem_write(image.stubs["nr_cpu_ids"], struct.pack("<I", 32))
            uc.mem_write(image.symbols["safg_enable"], struct.pack("<I", enabled))
            normal = image.symbols["sau_normal_util"]
            for index in range(8):
                offset = RING + 0x40000 + index * 0x2000 - normal
                uc.mem_write(RING + 0xf0000 + index * 8, struct.pack("<Q", offset))
            offset = struct.unpack("<Q", uc.mem_read(RING + 0xf0000 + cpu * 8, 8))[0]
            wrq = image.symbols["walt_rq"] + offset
            uc.mem_write(wrq + 8, struct.pack("<Q", RING + 0xd000))
            uc.mem_write(wrq + 632, struct.pack("<Q", capacity))
            uc.mem_write(RING + 0xd000 + 40, struct.pack("<I", freq))
            scale_addr = image.symbols.get("cpu_scale", normal + 0x1000) + offset
            uc.mem_write(scale_addr, struct.pack("<Q", scale))
            for name, values in (("sau_cntr", [0] * 4), ("sau_prev_cntr", previous), ("sau_delta", old_delta)):
                uc.mem_write(image.symbols[name] + offset, struct.pack("<4Q", *values))
            for name, value in (("sau_last_update_time", last), ("sau_update_delta_time", 123),
                                ("sau_normal_util", old_util[0]), ("sau_stall_util", old_util[1])):
                uc.mem_write(image.symbols[name] + offset, struct.pack("<Q", value))
            image.call("safg_sau_update_tick_handler", 0, 0)
            state = []
            for name, size in (("sau_cntr", 32), ("sau_prev_cntr", 32), ("sau_delta", 32),
                               ("sau_last_update_time", 8), ("sau_update_delta_time", 8),
                               ("sau_normal_util", 8), ("sau_stall_util", 8)):
                state.append(bytes(uc.mem_read(image.symbols[name] + offset, size)))
            results.append((state, image.amu_reads))
        check("safg_sau_update_tick_handler", results, [cpu, enabled, last, elapsed, capacity, scale, freq])
    image = images[1]
    image.amu_supported = False
    image.amu_reads = 0
    image.uc.mem_write(image.symbols["safg_enable"], struct.pack("<I", 1))
    image.call("safg_sau_update_tick_handler", 0, 0)
    check("safg_tick_candidate_safety", [0, image.amu_reads], ["amu_unavailable"])


def safg_adjust_cases(images, check, rng):
    for _ in range(4000):
        cpu = rng.randrange(32)
        enabled = rng.choice((0, 1, 1, 1, 2))
        policy = rng.choice((-1, 0, 1, 2, 3, 4, 5, 6))
        pct = rng.choice((-1, 0, 1, 50, 90, 100, 150, 0x7fffffff))
        maximum = rng.choice((-1, 0, 1, 50, 100, 150, 0x7fffffff))
        normal = rng.choice((0, 1, 500, 1023, 1024, 1025, (1 << 64) - 1))
        stall = rng.choice((0, 1, 500, 1023, 1024, 1025, (1 << 64) - 1))
        original = rng.choice((0, 1, 512, 1024, 2048, (1 << 63), (1 << 64) - 1))
        results = []
        for image in images:
            uc = image.uc
            for name, value in (("safg_enable", enabled), ("safg_policy", policy),
                                ("safg_reduce_pct", pct), ("safg_reduce_maxutil_pct", maximum)):
                uc.mem_write(image.symbols[name], struct.pack("<I", value & 0xffffffff))
            offsets = RING + 0xf0000
            base = image.symbols["sau_normal_util"]
            for index in range(32):
                offset = RING + 0x40000 + index * 0x100 - base
                uc.mem_write(offsets + index * 8, struct.pack("<Q", offset))
            offset = struct.unpack("<Q", uc.mem_read(offsets + cpu * 8, 8))[0]
            uc.mem_write(base + offset, struct.pack("<Q", normal))
            uc.mem_write(image.symbols["sau_stall_util"] + offset, struct.pack("<Q", stall))
            if "nr_cpu_ids" in image.stubs:
                uc.mem_write(image.stubs["nr_cpu_ids"], struct.pack("<I", 32))
            ptr = RING + 0x9000
            uc.mem_write(ptr, struct.pack("<Q", original))
            result = image.call("safg_adjust_util", cpu, ptr) & 0xffffffff
            results.append((result, bytes(uc.mem_read(ptr, 8))))
        check("safg_adjust_util", results, [cpu, enabled, policy, pct, maximum, normal, stall, original])
    image = images[1]
    uc = image.uc
    uc.mem_write(image.symbols["safg_enable"], struct.pack("<I", 1))
    if "nr_cpu_ids" in image.stubs:
        uc.mem_write(image.stubs["nr_cpu_ids"], struct.pack("<I", 32))
    ptr = RING + 0x9000
    for cpu, address in ((32, ptr), (0xffffffff, ptr), (0, 0)):
        uc.mem_write(ptr, struct.pack("<Q", 777))
        result = image.call("safg_adjust_util", cpu, address) & 0xffffffff
        actual = (result, struct.unpack("<Q", uc.mem_read(ptr, 8))[0])
        check("safg_adjust_candidate_safety", [(cpu, 777), actual], [cpu, address])


def nbia_init_cases(images, check):
    def read_string(image, pointer):
        data = bytearray()
        for offset in range(128):
            byte = bytes(image.uc.mem_read(pointer + offset, 1))
            if byte == b"\0":
                return data.decode()
            data.extend(byte)
        raise ValueError("Unterminated attribute name")

    def attrs(image):
        uc = image.uc
        group = image.symbols["nbia_attr_group"]
        array = struct.unpack("<Q", uc.mem_read(group + 24, 8))[0]
        result = []
        for i in range(32):
            pointer = struct.unpack("<Q", uc.mem_read(array + 8 * i, 8))[0]
            if not pointer:
                return result
            name, mode = struct.unpack("<QH", uc.mem_read(pointer, 10))
            show, store = struct.unpack("<QQ", uc.mem_read(pointer + 16, 16))
            result.append((read_string(image, name), mode, bool(show), bool(store)))
        raise ValueError("Unterminated attribute list")

    check("nbia_init_attributes", [attrs(image) for image in images], ["stock_order_mode_callbacks"])
    image = images[1]
    uc = image.uc
    expected = {
        "ring": (0xfffffff4, ["createRingBuffer"]),
        "kobject": (0xfffffff4, ["createRingBuffer", "kobject_create_and_add", "destroyRingBuffer"]),
        "worker": (0xfffffff4, ["createRingBuffer", "kobject_create_and_add", "nbia_start_worker",
                                 "kobject_put", "destroyRingBuffer"]),
        "hook": (0xffffffea, ["createRingBuffer", "kobject_create_and_add", "nbia_start_worker",
                              "tracepoint_probe_register", "nbia_stop_worker", "kobject_put", "destroyRingBuffer"]),
        "tick_hook": (0xffffffea, ["createRingBuffer", "kobject_create_and_add", "nbia_start_worker",
                                   "tracepoint_probe_register", "tracepoint_probe_register",
                                   "tracepoint_probe_unregister", "synchronize_srcu", "synchronize_rcu",
                                   "nbia_stop_worker", "kobject_put", "destroyRingBuffer"]),
        "sysfs": (0xfffffff4, ["createRingBuffer", "kobject_create_and_add", "nbia_start_worker",
                               "tracepoint_probe_register", "tracepoint_probe_register", "sysfs_create_group",
                               "tracepoint_probe_unregister", "tracepoint_probe_unregister",
                               "synchronize_srcu", "synchronize_rcu", "nbia_stop_worker", "kobject_put",
                               "destroyRingBuffer"]),
        None: (0, ["createRingBuffer", "kobject_create_and_add", "nbia_start_worker",
                   "tracepoint_probe_register", "tracepoint_probe_register", "sysfs_create_group"]),
    }
    for failure, (return_value, calls) in expected.items():
        image.reset_heap()
        image.init_mode, image.init_failure, image.init_calls = True, failure, []
        uc.mem_write(image.symbols["r_buffer"], bytes(8))
        uc.mem_write(image.symbols["scp_udata"], bytes([0xff]) * 272)
        result = image.call("nbia_init") & 0xffffffff
        image.init_mode = False
        active = struct.unpack("<Q", uc.mem_read(image.symbols["scp_udata"] + 0xf8, 8))[0]
        ring = struct.unpack("<Q", uc.mem_read(image.symbols["r_buffer"], 8))[0]
        actual = (result, image.init_calls[:], active, bool(ring))
        check("nbia_init_failure_safety", [(return_value, calls, 32000000, failure is None), actual], [failure])


def scp_control_cases(images, check):
    values = (b"", b"0", b"1", b"2", b"-1", b"-2", b"60000", b"60001", b"32000",
              b"+1junk", b"nonsense", b"4294967295", b"4294967296", b"  -1 \n")
    for name, text, debug in itertools.product(
            ("sched_class_persisted_debug", "sched_class_persisted_active_tms"), values, (0, 1)):
        results = []
        for image in images:
            uc = image.uc
            scp, source, output = image.symbols["scp_udata"], RING + 0xf100, RING + 0xf400
            uc.mem_write(scp, bytes(0x110))
            uc.mem_write(scp + 0xf8, struct.pack("<Q", 32000000))
            uc.mem_write(scp + 0x108, bytes([debug]))
            uc.mem_write(image.symbols["sched_nbia_class_persisted_debug"], struct.pack("<I", 7))
            uc.mem_write(source, text + b"\0" + bytes(256))
            uc.mem_write(output, bytes(256))
            image.logs = []
            result = image.call(name + "_store", 0, 0, source, len(text))
            shown = image.call(name + "_show", 0, 0, output)
            results.append((result, shown, bytes(uc.mem_read(output, 256)),
                            bytes(uc.mem_read(scp + 0xf8, 17)),
                            bytes(uc.mem_read(image.symbols["sched_nbia_class_persisted_debug"], 4)),
                            image.logs[:]))
        check(name + "_store_show", results, [text.decode(), debug])


def priority_cases(images, check):
    sequences = [
        (b"",), (b"no delimiter",), (b"1@2",), (b"-1@2@0@120",),
        (b"1@0@0@120",), (b"1@2@1@120",), (b"1@2@0@100",), (b"1@2@0@101",),
        (b"1@2@7@140@5",), (b"1@2@3@139@-1",), (b"0@0@0@0@0",),
        (b"0@-1@0@0",), (b"1@@2@0@120",), (b"1@2@0@120", b"1@2@3@130@8",
         b"1@3@7@110", b"0@2@0@0", b"0@3@0@0"),
        (b"1@2@0@120", b"0@0@0@0@0"),
        tuple(("1@%d@0@120@0" % i).encode() for i in range(1, 103)),
    ]
    for sequence in sequences:
        results = []
        for image in images:
            uc = image.uc
            for symbol, data in (("sched_prio_adjusted_info", bytes(2000)),
                                 ("prio_adj_info_data_changed", bytes(1)),
                                 ("ring_array_index", bytes(4))):
                uc.mem_write(image.symbols[symbol], data)
            image.logs = []
            returns = []
            for text in sequence:
                source = RING + 0xf100
                uc.mem_write(source, text + b"\0" + bytes(256))
                returns.append(image.call("sched_prio_adjusted_info_store", 0, 0, source, len(text)) & 0xffffffff)
            output = RING + 0xf400
            uc.mem_write(output, bytes(256))
            shown = image.call("sched_prio_adjusted_info_show", 0, 0, output) & 0xffffffff
            results.append((returns, shown, bytes(uc.mem_read(output, 256)),
                            bytes(uc.mem_read(image.symbols["sched_prio_adjusted_info"], 2000)),
                            bytes(uc.mem_read(image.symbols["prio_adj_info_data_changed"], 1)),
                            bytes(uc.mem_read(image.symbols["ring_array_index"], 4)), image.logs[:]))
        check("priority_store_show", results, [x.decode() for x in sequence[:5]] + [len(sequence)])

    # Stock traps on a negative remainder after the signed counter wraps.
    image = images[1]
    uc = image.uc
    table = image.symbols["sched_prio_adjusted_info"]
    entries = b"".join(struct.pack("<5i", 1, i + 1, 0, 120, 0) for i in range(100))
    uc.mem_write(table, entries)
    uc.mem_write(image.symbols["ring_array_index"], struct.pack("<I", 0xffffffff))
    source = RING + 0xf100
    uc.mem_write(source, b"1@999@0@120@0\0" + bytes(256))
    image.call("sched_prio_adjusted_info_store", 0, 0, source, 13)
    actual = (bytes(uc.mem_read(table + 95 * 20, 20)),
              struct.unpack("<I", uc.mem_read(image.symbols["ring_array_index"], 4))[0])
    check("priority_candidate_safety", [(struct.pack("<5i", 1, 999, 0, 120, 0), 0), actual],
          ["wrapped_index"])


def run(stock, candidate):
    if digest(stock) != STOCK_SHA256:
        raise ValueError("Unexpected stock module hash")
    images = [Image(stock), Image(candidate)]
    rng = random.Random(809)
    counts = {name: 0 for name in FUNCTIONS + ("isEquels", "createRingBuffer", "destroyRingBuffer", "nbia_task_demand_boost", "nbia_fork_init",
                                                   "q_affinity_work", "nbia_affinity_ctrl_work", "change_allowed", "change_affinity",
                                                   "nbia_sched_setaffinity_early", "nbia_update_cpus_allowed")}
    for name in ("sched_nbia_debug", "sched_nbia_queuework_enable", "sched_nbia_rate_tns",
                 "sched_nbia_rbuffer_size"):
        counts[name + "_store_show"] = 0
    counts["get_early_migrate"] = 0
    counts["migrate_store_show"] = 0
    counts["migrate_candidate_safety"] = 0
    for name in ("q_restore_cfs_task", "q_restore_log_safety", "restore_task_to_cfs_work", "check_scpt_child_state"):
        counts[name] = 0
    for name in ("sched_class_persisted_debug", "sched_class_persisted_active_tms"):
        counts[name + "_store_show"] = 0
    counts["priority_store_show"] = 0
    counts["priority_candidate_safety"] = 0
    counts["nbia_wakeup_new_task"] = 0
    counts["wakeup_candidate_null_safety"] = 0
    counts["atoi"] = 0
    counts["affinity_sysfs_store_show"] = 0
    counts["affinity_sysfs_candidate_safety"] = 0
    counts["scp_config_store_show"] = 0
    counts["q_scp_work"] = 0
    counts["scp_work"] = 0
    counts["nbia_android_rvh_wakeup_success"] = 0
    counts["scp_candidate_safety"] = 0
    counts["walt_update_task_ravg"] = 0
    counts["update_history"] = 0
    counts["android_rvh_set_task_cpu"] = 0
    counts["android_rvh_enqueue_task"] = 0
    counts["task_fits_max"] = 0
    counts["android_rvh_update_misfit_status"] = 0
    counts["walt_find_new_ilb"] = 0
    counts["android_vh_dup_task_struct"] = 0
    counts["android_rvh_wake_up_new_task"] = 0
    counts["smart_freq_init"] = 0
    counts["early_walt_config"] = 0
    counts["walt_config"] = 0
    counts["walt_map_util_freq"] = 0
    counts["walt_frequency_candidate_safety"] = 0
    counts["safg_sau_update_tick_handler"] = 0
    counts["safg_tick_candidate_safety"] = 0
    counts["safg_adjust_util"] = 0
    counts["safg_adjust_candidate_safety"] = 0
    counts["nbia_init_attributes"] = 0
    counts["nbia_init_failure_safety"] = 0
    failures = []

    def check(name, results, case):
        counts[name] += 1
        if results[0] != results[1]:
            failures.append({"function": name, "case": case})

    for size in range(2, 9):
        for head in range(size):
            for tail in range(size):
                for flags in (0, 1):
                    palette = [tuple([rng.randrange(3) for _ in range(4)] +
                                     [rng.randrange(1 << 32) for _ in range(9)]) for _ in range(3)]
                    items = [rng.choice(palette) for _ in range(size)]
                    output = rng.choice(palette)
                    case = [size, head, tail, flags]
                    for name in FUNCTIONS + ("isEquels",):
                        results = []
                        for image in images:
                            image.setup(head, tail, size, items, flags, output)
                            if name in ("addItem", "getMostFrequent", "isEquels"):
                                args = (RING, OUTPUT) if name != "isEquels" else (RING + 0x1000, OUTPUT)
                            elif name == "print":
                                args = (RING + 0x1000, head, 1)
                            elif name == "dumpToBuf":
                                args = ()
                            else:
                                args = (RING, 1)
                            result = image.call(name, *args)
                            results.append(image.snapshot(size, result, name == "dumpToBuf"))
                        check(name, results, case)

    null_cases = ("isEmpty", "isFull", "getCnt", "getSize", "setSize", "debug",
                  "clear", "addItem", "getMostFrequent", "dump", "printAttr",
                  "destroyRingBuffer")
    for name in null_cases:
        results = []
        for image in images:
            image.setup(0, 0, 2, [tuple([0] * 13)] * 2, 0, tuple([0] * 13))
            result = image.call(name, 0, OUTPUT if name in ("addItem", "getMostFrequent") else 1)
            results.append((None if name == "destroyRingBuffer" else result & 0xffffffff, image.logs[:]))
        check(name, results, ["null ring"])
    results = []
    for image in images:
        image.setup(0, 1, 2, [tuple([0] * 13)] * 2, 0, tuple([0] * 13))
        result = image.call("getMostFrequent", RING, 0)
        results.append((result & 0xffffffff, image.logs[:]))
    check("getMostFrequent", results, ["null output"])

    for size in (-1, 0, 1, 2, 3, 5, 8):
        results = []
        for image in images:
            image.reset_heap()
            image.logs = []
            ring = image.call("createRingBuffer", size)
            if ring:
                header = struct.unpack("<h6xQQiii", image.uc.mem_read(ring, 36))
                _, data, votes, actual_size, head, tail = header
                ops = struct.unpack("<11Q", image.uc.mem_read(ring + 40, 88))
                expected = tuple(image.symbols[name] for name in OPS)
                state = (header, ops == expected, bytes(image.uc.mem_read(data, size * 88)),
                         bytes(image.uc.mem_read(votes, size * 4)), actual_size, head, tail)
            else:
                state = None
            results.append((bool(ring), state, image.allocations[:], image.logs[:]))
        check("createRingBuffer", results, [size])
        if size > 1:
            results = []
            for image in images:
                image.reset_heap()
                ring = image.call("createRingBuffer", size)
                image.logs = []
                image.call("destroyRingBuffer", ring)
                results.append((image.frees[:], image.logs[:]))
            check("destroyRingBuffer", results, [size])
    boost_cases = 0
    for pid, demand, disabled, enabled, debug, entries in boost_vectors(rng):
        results = []
        for image in images:
            uc = image.uc
            uc.mem_write(image.symbols["walt_disabled"], bytes([disabled]))
            uc.mem_write(image.symbols["sysctl_sched_nbia_dp"], struct.pack("<i", enabled))
            uc.mem_write(image.symbols["sched_nbia_debug"], struct.pack("<i", debug))
            uc.mem_write(image.symbols["sysctl_sched_nbia_dp_array"], struct.pack("<12I", *entries))
            task = RING + 0xb000
            # The stock and prepared NX809J task_struct place pid at offset 0x708.
            uc.mem_write(task + 0x708, struct.pack("<I", pid))
            image.logs = []
            result = image.call("nbia_task_demand_boost", task, demand)
            results.append((result & 0xffffffff, image.logs[:]))
        check("nbia_task_demand_boost", results, [pid, demand, disabled, enabled, debug, entries])
        boost_cases += 1
    for _ in range(500):
        uid, mask = rng.randrange(20000), rng.getrandbits(64)
        prio, present = rng.randrange(100, 140), rng.randrange(2)
        initial = rng.randbytes(512)
        results = []
        # Stock writes task+0xec0 and related offsets. The prepared kernel uses
        # dynamic vendor data at task+0x1440, so compare the projected state.
        for image, vendor_offset in zip(images, (3320, 5184)):
            uc, task, cred = image.uc, RING + 0xb000, RING + 0xe000
            uc.mem_write(task + vendor_offset, initial)
            uc.mem_write(task + 2296, struct.pack("<Q", cred if present else 0))
            uc.mem_write(cred + 8, struct.pack("<I", uid))
            uc.mem_write(task + 1392, struct.pack("<Q", mask))
            uc.mem_write(task + 152, struct.pack("<i", prio))
            result = image.call("nbia_fork_init", task)
            results.append((result, bytes(uc.mem_read(task + vendor_offset, 512))))
        check("nbia_fork_init", results, [uid, mask, prio, present])
    affinity_cases(images, check, rng)
    control_cases(images, check)
    migrate_cases(images, check)
    restore_cases(images, check)
    scp_control_cases(images, check)
    priority_cases(images, check)
    wakeup_cases(images, check, rng)
    extra_sysfs_cases(images, check)
    scp_config_cases(images, check)
    scp_work_cases(images, check, rng)
    scp_wakeup_safety_cases(images, check)
    nbia_init_cases(images, check)
    safg_adjust_cases(images, check, rng)
    safg_tick_cases(images, check, rng)
    walt_frequency_cases(images, check, rng)
    walt_config_cases(images, check)
    smart_frequency_init_cases(images, check)
    walt_wakeup_hook_cases(images, check)
    duplicate_task_clear_cases(images, check)
    ilb_selection_cases(images, check, rng)
    misfit_status_cases(images, check)
    task_fits_max_cases(images, check)
    enqueue_cases(images, check)
    set_task_cpu_cases(images, check)
    history_cases(images, check)
    ravg_cases(images, check)
    return {"scope": "Bounded ARM64 emulation with kernel stubs, not a device test",
            "stock_sha256": digest(stock), "candidate_sha256": digest(candidate),
            "seed": 809, "sizes": [2, 8], "boost_cases": boost_cases, "cases_by_function": counts,
            "failures": failures, "passed": not failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = run(args.stock, args.candidate)
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
