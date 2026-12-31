#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the IPA object exports used by QCACLD3 against the local stock modules."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from assemble_source_module_symvers import module_exports, versions
from compare_module_kcfi import inspect as kcfi
from prepare_qrtr_gunyah_source_link import kernel_exports

OBJECTS = ("ipa_clients/ipa_wdi3.o", "ipa_v3/ipa_dp.o", "ipa_v3/ipa_utils.o",
           "ipa_v3/ipa_intf.o", "ipa_v3/ipa_uc_wdi.o", "ipa_v3/ipa.o")
SOURCE_PREFIX = "vendor/qcom/opensource/dataipa/"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def functions(path):
    result = {}
    sections = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected a little-endian AArch64 relocatable: " + str(path))
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx, size = sym["st_shndx"], sym["st_size"]
            if sym["st_info"]["type"] != "STT_FUNC" or not isinstance(idx, int) or not size:
                continue
            start = sym["st_value"]
            if idx not in sections:
                sections[idx] = elf.get_section(idx).data()
            data = sections[idx][start:start + size]
            if len(data) != size:
                raise ValueError("Invalid function extent: " + sym.name)
            result.setdefault(sym.name, []).append((size, hashlib.sha256(data).hexdigest()))
    return result


def references(path, wanted):
    """Resolve direct ELF references conservatively. Anonymous targets stay unresolved."""
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        sections = list(elf.iter_sections())
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        ranges, selected = defaultdict(list), {}
        for sym in symbols:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            typ = sym["st_info"]["type"]
            if isinstance(idx, int) and size and sym.name and typ in ("STT_FUNC", "STT_OBJECT"):
                ranges[idx].append((start, start + size, sym.name))
                if typ == "STT_FUNC" and sym.name in wanted:
                    if sym.name in selected:
                        raise ValueError("Ambiguous function: " + sym.name)
                    selected[sym.name] = (idx, start, size)
        starts = {}
        for idx, values in ranges.items():
            values.sort()
            starts[idx] = [v[0] for v in values]
        data = {}
        def target(sym, addend):
            idx = sym["st_shndx"]
            if idx == "SHN_UNDEF":
                return ("symbol", sym.name, addend)
            if not isinstance(idx, int) or idx >= len(sections):
                return ("unresolved",)
            offset = sym["st_value"] + addend
            if sections[idx].name.startswith(".rodata.str"):
                if idx not in data:
                    data[idx] = sections[idx].data()
                end = data[idx].find(b"\0", offset) if offset >= 0 else -1
                if end >= 0:
                    return ("literal", data[idx][offset:end].hex())
            if sym.name and sym["st_info"]["type"] != "STT_SECTION":
                return ("symbol", sym.name, addend)
            j = bisect_right(starts.get(idx, []), offset) - 1
            if j >= 0:
                start, end, name = ranges[idx][j]
                if start <= offset < end:
                    return ("symbol", name, offset - start)
            return ("unresolved", sections[idx].name, offset)

        selected_ranges = defaultdict(list)
        for name, (idx, start, size) in selected.items():
            selected_ranges[idx].append((start, start + size, name))
        selected_starts = {}
        for idx, values in selected_ranges.items():
            values.sort()
            selected_starts[idx] = [v[0] for v in values]
        rels = defaultdict(list)
        for sec in sections:
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in selected_ranges:
                continue
            idx = sec["sh_info"]
            symtab = sections[sec["sh_link"]]
            for rel in sec.iter_relocations():
                pos = rel["r_offset"]
                j = bisect_right(selected_starts[idx], pos) - 1
                if j < 0 or pos >= selected_ranges[idx][j][1]:
                    continue
                rels[idx].append((rel["r_offset"], rel["r_info_type"],
                                  target(symtab.get_symbol(rel["r_info_sym"]), rel["r_addend"])))
        for name, (idx, start, size) in selected.items():
            result[name] = sorted((pos - start, typ, dst) for pos, typ, dst in rels[idx]
                                  if start <= pos < start + size)
    return result


def jump_table_proof(stock, candidate, a, b, function_size):
    """Check the anonymous table referenced by ipa_setup_sys_pipe."""
    def table(path, refs):
        offsets = {dst[2] for _, _, dst in refs
                   if dst[0] == "unresolved" and dst[1] == ".rodata"}
        if len(offsets) != 1:
            raise ValueError("Unexpected IPA table references")
        offset = offsets.pop()
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            index = elf.get_section_index(".rodata")
            data = elf.get_section(index).data()[offset:offset + 468]
            if len(data) != 468:
                raise ValueError("Truncated IPA table")
            for section in elf.iter_sections():
                if section["sh_type"] == "SHT_RELA" and section["sh_info"] == index:
                    if any(offset <= r["r_offset"] < offset + len(data)
                           for r in section.iter_relocations()):
                        raise ValueError("Relocated IPA table")
        return data

    x, y = table(stock, a), table(candidate, b)
    values = struct.unpack("<117I", y)
    if x != y or not all(v % 4 == 0 and v < function_size for v in values):
        raise ValueError("IPA jump table differs or points outside the function")
    def normalize(refs):
        return [(pos, typ, ("ipa_table",) if dst[0] == "unresolved" and dst[1] == ".rodata" else dst)
                for pos, typ, dst in refs]
    return dict(bytes=len(y), entries=len(values), sha256=hashlib.sha256(y).hexdigest(),
                aligned_in_function=True, references_match=normalize(a) == normalize(b))


def audit(stock_dir, object_root, source_root, manifest):
    sources = json.loads(manifest.read_text())["files"]
    for name, row in sources.items():
        if digest(source_root / name.removeprefix(SOURCE_PREFIX)) != row["sha256"]:
            raise ValueError("IPA source hash mismatch: " + name)
    stock, qca = stock_dir / "ipam.ko", stock_dir / "qca_cld3_peach_v2.ko"
    if digest(stock) != "503e31e9e6061043aea8d85dbceb280af959b697fcb34f7b563c98bd4a5283f5":
        raise ValueError("Unexpected stock IPA")
    if digest(qca) != "e3c69b594beddb512a73f3e79df21f3f59a8b4037ebab7af013f9b5923c207c2":
        raise ValueError("Unexpected stock QCACLD3")
    wanted = versions(qca, "--show-modversions")
    original = {n: (crc, kind, ns) for n, crc, kind, ns in module_exports(stock) if n in wanted}
    old_funcs, old_tags = functions(stock), kcfi(stock)
    old_refs = references(stock, set(original))
    rows, objects = {}, {}
    for rel in OBJECTS:
        path = object_root / rel
        exports, funcs, tags = kernel_exports(path), functions(path), kcfi(path)
        command = path.with_name("." + path.name + ".cmd").read_text()
        cmd = command.splitlines()[0]
        for flag in ("-DMODULE", "-fsanitize=kcfi", "-fsanitize=array-bounds", "-fsanitize=local-bounds"):
            if flag not in cmd:
                raise ValueError("Missing module build flag: " + flag)
        source = SOURCE_PREFIX + "drivers/platform/msm/ipa/" + str(Path(rel).with_suffix(".c"))
        if source not in sources:
            raise ValueError("Missing source in manifest: " + source)
        if str((source_root / source.removeprefix(SOURCE_PREFIX)).resolve()) not in command:
            raise ValueError("Object was built from another source: " + rel)
        new_refs = references(path, set(original))
        objects[rel] = dict(sha256=digest(path), source=source)
        for name, value in exports.items():
            if name not in wanted:
                continue
            if name in rows or name not in original or value != original[name] or value[0] != wanted[name]:
                raise ValueError("Duplicate or mismatched export: " + name)
            if len(old_funcs.get(name, [])) != 1 or len(funcs.get(name, [])) != 1:
                raise ValueError("Missing or ambiguous function: " + name)
            a, b = old_funcs[name][0], funcs[name][0]
            refs_a, refs_b = old_refs[name], new_refs[name]
            resolved = not any(dst[0] == "unresolved" for _, _, dst in refs_a + refs_b)
            table = (jump_table_proof(stock, path, refs_a, refs_b, b[0])
                     if name == "ipa_setup_sys_pipe" else None)
            crc, kind, ns = value
            rows[name] = dict(crc=crc, kind=kind, namespace=ns, object=rel,
                              stock_size=a[0], candidate_size=b[0], raw_match=a == b,
                              direct_references_match=resolved and refs_a == refs_b,
                              table_resolved_match=bool(table and table["references_match"]),
                              table_proof=table,
                              reference_counts=[len(refs_a), len(refs_b)],
                              kcfi_match=bool(old_tags.get(name) and old_tags.get(name) == tags.get(name)))
    if len(original) != 28 or set(rows) != set(original):
        raise ValueError("Unexpected scoped IPA coverage")
    if not all(row["kcfi_match"] for row in rows.values()):
        raise ValueError("Scoped KCFI mismatch")
    return dict(state="offline_partial_object_audit", stock_sha256=digest(stock),
                qca_sha256=digest(qca), manifest_sha256=digest(manifest),
                full_module_built=False, hardware_tested=False, objects=objects, symbols=rows,
                counts=dict(symbols=len(rows), crc_matches=len(rows),
                            kcfi_matches=sum(r["kcfi_match"] for r in rows.values()),
                            direct_reference_matches=sum(r["direct_references_match"] for r in rows.values()),
                            table_resolved_matches=sum(r["table_resolved_match"] for r in rows.values()),
                            raw_matches=sum(r["raw_match"] for r in rows.values())))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock-dir", "object-root", "source-root", "manifest", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = audit(a.stock_dir, a.object_root, a.source_root, a.manifest)
    with a.output.open("x") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    print(result["counts"])


if __name__ == "__main__":
    main()
