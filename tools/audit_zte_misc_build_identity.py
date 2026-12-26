#!/usr/bin/env python3
"""Read-only audit of local zte_misc build identity and observed import CRCs."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import struct

from compare_module_versions import versions
from compare_zte_misc_exports import export_crcs


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def modinfo(path, field):
    return subprocess.check_output(
        ["modinfo", "-F", field, str(path)], text=True
    ).strip()


def export_metadata(path):
    """Read export class and namespace from an ELF64 little-endian module."""
    data = path.read_bytes()
    if data[:6] != b"\x7fELF\x02\x01":
        raise ValueError("Expected little-endian ELF64")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", data)
    start, size, count, names_index = header[6], header[11], header[12], header[13]
    if size != 64 or not count or names_index >= count:
        raise ValueError("Invalid section table")
    sections = [struct.unpack_from("<IIQQQQIIQQ", data, start + i * size)
                for i in range(count)]

    def string_at(table, offset):
        if offset >= table[5]:
            raise ValueError("Invalid string offset")
        begin = table[4] + offset
        end = data.find(b"\0", begin, table[4] + table[5])
        if end < 0:
            raise ValueError("Unterminated string")
        return data[begin:end].decode("ascii")

    section_names = sections[names_index]
    symbols = {}
    for section in sections:
        if section[1] != 2:
            continue
        if section[9] != 24:
            raise ValueError("Invalid symbol table")
        strings = sections[section[6]]
        for offset in range(section[4], section[4] + section[5], 24):
            name, _, _, index, value, _ = struct.unpack_from("<IBBHQQ", data, offset)
            symbol = string_at(strings, name)
            if symbol.startswith(("__ksymtab_", "__kstrtabns_")) and index < count:
                symbols[symbol] = (sections[index], value)
    result = {}
    for name in export_crcs(path):
        export_section, _ = symbols["__ksymtab_" + name]
        namespace_section, namespace_offset = symbols["__kstrtabns_" + name]
        result[name] = {
            "section": string_at(section_names, export_section[0]),
            "namespace": string_at(namespace_section, namespace_offset),
        }
    return result


def module_info(path):
    data = path.read_bytes()
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "vermagic": modinfo(path, "vermagic"),
        "signer": modinfo(path, "signer"),
        "signature_marker": data.endswith(b"~Module signature appended~\n"),
        "export_crcs": export_crcs(path),
        "export_metadata": export_metadata(path),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--kernel-release", required=True,
                        help="Observed running kernel release")
    parser.add_argument("--observed-modules", type=Path, required=True,
                        help="Directory of independently collected device modules")
    parser.add_argument("--device-config", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = module_info(args.stock), module_info(args.candidate)
    observed = {}
    files = sorted(args.observed_modules.glob("*.ko"))
    if not files:
        parser.error("No observed modules found")
    for path in files:
        for name, crc in versions(path, "--show-modversions").items():
            observed.setdefault(name, {}).setdefault(crc, []).append(path.name)
    imports = versions(args.candidate, "--show-modversions")
    stock_imports = versions(args.stock, "--show-modversions")
    matches, missing, conflicts = [], [], {}
    extra = {}
    for name, crc in sorted(imports.items()):
        witnesses = observed.get(name, {})
        if not witnesses:
            missing.append(name)
        elif set(witnesses) != {crc}:
            conflicts[name] = {"candidate": crc, "observed": witnesses}
        else:
            matches.append(name)
        if name not in stock_imports:
            extra[name] = {"candidate": crc, "observed": witnesses}
    config_bytes = args.device_config.read_bytes()
    config = (gzip.decompress(config_bytes) if config_bytes[:2] == b"\x1f\x8b"
              else config_bytes).decode().splitlines()
    keys = ("CONFIG_MODVERSIONS", "CONFIG_GENDWARFKSYMS", "CONFIG_CFI_CLANG",
            "CONFIG_MODULE_SIG", "CONFIG_MODULE_SIG_FORCE", "CONFIG_MODULE_SIG_PROTECT",
            "CONFIG_MODULE_SIG_PROTECT_LIST", "CONFIG_MODULE_FORCE_LOAD",
            "CONFIG_TRIM_UNUSED_KSYMS")
    selected = [line for line in config
                if any(line.startswith(k + "=") or line == "# " + k + " is not set"
                       for k in keys)]
    result = {
        "running_kernel_release": args.kernel_release,
        "stock": stock, "candidate": candidate,
        "candidate_release_matches_running": candidate["vermagic"].split()[0] == args.kernel_release,
        "stock_release_matches_running": stock["vermagic"].split()[0] == args.kernel_release,
        "export_crcs_match": stock["export_crcs"] == candidate["export_crcs"],
        "export_metadata_match": stock["export_metadata"] == candidate["export_metadata"],
        "observed_module_count": len(files),
        "candidate_import_count": len(imports),
        "observed_matching_imports": matches,
        "unobserved_imports": missing,
        "conflicting_imports": conflicts,
        "candidate_only_vs_stock": extra,
        "device_config_sha256": sha256(args.device_config),
        "device_config_selected": selected,
        "limitations": [
            "Observed module imports are evidence of requested CRCs, not a full kernel symvers.",
            "Matching metadata does not establish loader acceptance, signatures or runtime behavior.",
        ],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
