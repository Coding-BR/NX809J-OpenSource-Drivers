#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the pinned OnePlus Awinic source offline and compare its object."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import re
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-haptic-86938-oneplus-probe/sources.json"
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare_sources(cache, target, download=False):
    entries = json.loads(MANIFEST.read_text())
    for entry in entries:
        relative = Path(entry["path"])
        source = cache / relative
        if not source.exists() and download:
            with urllib.request.urlopen(entry["url"], timeout=45) as response:
                data = response.read()
            if sha(data) != entry["sha256"]:
                raise ValueError("Downloaded source hash mismatch: " + str(relative))
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(data)
        data = source.read_bytes()
        if sha(data) != entry["sha256"]:
            raise ValueError("Source hash mismatch: " + str(relative))
        # Match the upstream CRLF normalization and map the chip-family symbol
        # spelling for comparison with the stock aw8693x symbols.
        data = data.replace(b"\r", b"")
        if relative.parts[0] == "aw_haptic":
            data = data.replace(b"aw8693xs", b"aw8693x")
        dest = target / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    module = target / "aw_haptic"
    (module / "Makefile").write_text(
        "obj-m += haptic_86938.o\n"
        "haptic_86938-y := haptic_hv.o aw8693xs.o aw8692x.o aw869xx.o\n"
        "ccflags-y += -DOPLUS_FEATURE_CHG_BASIC\n")
    return module



def apply_nx809j_vbat(module):
    """Port the VBAT register definitions from the pinned GPL Awinic source."""
    reference = ROOT / "references/nx809j-haptic-86938-source-probe"
    entries = json.loads((reference / "sources.json").read_text())
    entry = next(e for e in entries if e["path"] == "upstream/haptic_hv_reg.h")
    data = (reference / entry["path"]).read_bytes()
    if sha(data) != entry["local_sha256"]:
        raise ValueError("AW8693X register source hash mismatch")
    names = ("AW8693X_REG_VBATCTRL", "AW8693X_BIT_VBATCTRL_VBAT_MODE_MASK",
             "AW8693X_BIT_VBATCTRL_VBAT_MODE_HW", "AW8693X_BIT_VBATCTRL_VBAT_MODE_SW")
    definitions = []
    for name in names:
        match = re.search(r"^#define\s+" + name + r"\s+(.+)$", data.decode(), re.M)
        if not match:
            raise ValueError("Missing register definition: " + name)
        definitions.append("#define NX809J_" + name + " " + match.group(1))
    (module / "nx809j_aw86938_vbat_regs.h").write_text(
        "// SPDX-License-Identifier: GPL-2.0\n"
        "/* From the pinned Awinic AW8693X register header. */\n" +
        "\n".join(definitions) + "\n")
    source = module / "aw8693xs.c"
    text = source.read_text()
    include = '#include "haptic_hv_reg.h"'
    if text.count(include) != 1:
        raise ValueError("Unexpected register include")
    text = text.replace(include, include + '\n#include "nx809j_aw86938_vbat_regs.h"')
    replacement = """static void aw8693x_vbat_mode_config(struct aw_haptic *aw_haptic, uint8_t flag)
{
    if (flag == AW_CONT_VBAT_HW_COMP_MODE)
        i2c_w_bits(aw_haptic, NX809J_AW8693X_REG_VBATCTRL,
                   NX809J_AW8693X_BIT_VBATCTRL_VBAT_MODE_MASK,
                   NX809J_AW8693X_BIT_VBATCTRL_VBAT_MODE_HW);
    else
        i2c_w_bits(aw_haptic, NX809J_AW8693X_REG_VBATCTRL,
                   NX809J_AW8693X_BIT_VBATCTRL_VBAT_MODE_MASK,
                   NX809J_AW8693X_BIT_VBATCTRL_VBAT_MODE_SW);
}"""
    pattern = r"static void aw8693x_vbat_mode_config\(struct aw_haptic \*aw_haptic, uint8_t flag\)\n\{.*?\n\}"
    text, count = re.subn(pattern, replacement, text, flags=re.S)
    if count != 1:
        raise ValueError("Unexpected VBAT function definition")
    source.write_text(text)



CHIP_OPERATIONS = (
    "set_pwm", "set_wav_seq", "set_wav_loop", "set_rtp_data",
    "play_go", "get_glb_state", "get_prctmode", "get_first_wave_addr",
    "get_osc_status", "rtp_get_fifo_afs", "rtp_get_fifo_aes", "get_trim_lra",
    "vbat_mode_config",
)


def function_span(text, name):
    pattern = r"(?m)^static [^\n]+\b" + re.escape(name) + r"\([^;]*?\)\s*\{"
    matches = list(re.finditer(pattern, text))
    if len(matches) != 1:
        raise ValueError("Expected one definition of " + name)
    start, pos = matches[0].start(), matches[0].end()
    depth = 1
    while depth and pos < len(text):
        depth += (text[pos] == "{") - (text[pos] == "}")
        pos += 1
    if depth:
        raise ValueError("Unterminated function " + name)
    return start, pos


def apply_nx809j_chip_ops(module):
    """Port selected chip operations from the pinned GPL Awinic source."""
    reference = ROOT / "references/nx809j-haptic-86938-source-probe"
    manifest = json.loads((reference / "sources.json").read_text())
    def pinned(name):
        entry = next(e for e in manifest if e["path"] == "upstream/" + name)
        data = (reference / entry["path"]).read_bytes()
        if sha(data) != entry["local_sha256"]:
            raise ValueError("Pinned source hash mismatch: " + name)
        return data.decode()

    old, header = pinned("aw8693x.c"), pinned("haptic_hv_reg.h")
    source = module / "aw8693xs.c"
    text = source.read_text()
    # The active Oplus branch already uses the stock clamp and register values.
    # The stock function has no printk call, so remove the extra upstream log.
    log = '\taw_dev_info("%s: bst_vol 0x%02X", __func__, bst_vol);\n'
    if text.count(log) != 1:
        raise ValueError("Unexpected boost-voltage logging statement")
    text = text.replace(log, "")
    bodies = []
    for suffix in CHIP_OPERATIONS:
        name = "aw8693x_" + suffix
        start, end = function_span(old, name)
        body = old[start:end]
        for before, after in (
            ("haptic_hv_i2c_write_bits", "i2c_w_bits"),
            ("haptic_hv_i2c_writes", "i2c_w_bytes"),
            ("haptic_hv_i2c_reads", "i2c_r_bytes"),
            ("aw_info(", "aw_dev_info("), ("aw_err(", "aw_dev_err("),
            ("aw_dbg(", "aw_dev_dbg("),
        ):
            body = body.replace(before, after)
        if suffix == "set_pwm":
            # The NX809J supports the fourth 8 kHz mode. The older Awinic
            # implementation omits it, while the OnePlus source includes it.
            marker = "\tdefault:"
            if body.count(marker) != 1:
                raise ValueError("Unexpected PWM switch")
            body = body.replace(marker, """\tcase AW_PWM_8K:
\t\thaptic_hv_i2c_write_bits(aw_haptic, AW8693X_REG_SYSCTRL4,
\t\t\t\t AW8693X_BIT_SYSCTRL4_WAVDAT_MODE_MASK,
\t\t\t\t AW8693X_BIT_SYSCTRL4_WAVDAT_8K);
\t\tbreak;
""" + marker)
            body = body.replace("haptic_hv_i2c_write_bits", "i2c_w_bits")
        body = re.sub(r"\b(AW8693X_|AW869X_)", r"NX809J_\1", body)
        bodies.append(body)
        start, end = function_span(text, name)
        text = text[:start] + body + text[end:]
    # Retain only the referenced definitions and their dependencies.
    lines = header.splitlines(keepends=True)
    definitions = {}
    i = 0
    while i < len(lines):
        match = re.match(r"#define\s+((?:AW8693X_|AW869X_)\w+)", lines[i])
        if match:
            line = lines[i]
            while line.rstrip().endswith("\\"):
                i += 1
                line += lines[i]
            definitions[match.group(1)] = line
        i += 1
    needed = set(re.findall(r"NX809J_((?:AW8693X_|AW869X_)\w+)", "\n".join(bodies)))
    pending = list(needed)
    while pending:
        name = pending.pop()
        if name not in definitions:
            raise ValueError("Missing register definition: " + name)
        for dep in re.findall(r"\b((?:AW8693X_|AW869X_)\w+)", definitions[name]):
            if dep not in needed:
                needed.add(dep)
                pending.append(dep)
    selected = []
    for name in sorted(needed):
        selected.append(re.sub(r"\b(AW8693X_|AW869X_)", r"NX809J_\1", definitions[name]))
    (module / "nx809j_aw8693x_regs.h").write_text(
        "// SPDX-License-Identifier: GPL-2.0\n"
        "/* Definitions from the pinned Awinic AW8693X header. */\n" + "".join(selected))
    include = '#include "haptic_hv_reg.h"'
    if text.count(include) != 1:
        raise ValueError("Unexpected register include")
    source.write_text(text.replace(include, include + '\n#include "nx809j_aw8693x_regs.h"'))


def apply_nx809j_richtap_clean(module):
    """Port the stock buffer reset semantics into the pinned source base."""
    source = module / "haptic_hv.c"
    text = source.read_text()
    start, end = function_span(text, "haptic_clean_buf")
    old_call = "haptic_clean_buf(aw_haptic, MMAP_BUF_DATA_INVALID);"
    if text.count(old_call) != 1:
        raise ValueError("Unexpected active buffer reset call")
    header = ROOT / "drivers/haptic_86938_review/nx809j_richtap_clean_buf.h"
    shutil.copyfile(header, module / header.name)
    text = text[:start] + '#include "' + header.name + '"' + text[end:]
    text = text.replace(old_call, "richtap_clean_buf(aw_haptic);")
    source.write_text(text)


def apply_nx809j_richtap_file_ops(module):
    """Stage the reconstructed callbacks without registering a device."""
    source = module / "haptic_hv.c"
    header = ROOT / "drivers/haptic_86938_review/nx809j_richtap_file_ops.h"
    text = source.read_text()
    if header.name in text or any(name in text for name in ("richtap_file_open(", "richtap_file_release(",
                                     "richtap_read(", "richtap_write(")):
        raise ValueError("Unexpected existing RichTap file callbacks")
    shutil.copyfile(header, module / header.name)
    source.write_text(text + '\n#ifdef AAC_RICHTAP\n#include "' + header.name + '"\n#endif\n')


def apply_nx809j_richtap_mmap(module):
    """Stage the mmap callback and zero the backing allocation."""
    source = module / "haptic_hv.c"
    header = ROOT / "drivers/haptic_86938_review/nx809j_richtap_mmap.h"
    text = source.read_text()
    allocation = "__get_free_pages(GFP_KERNEL, RICHTAP_MMAP_PAGE_ORDER)"
    if text.count(allocation) != 1 or header.name in text:
        raise ValueError("Unexpected RichTap allocation or existing mmap callback")
    shutil.copyfile(header, module / header.name)
    text = text.replace(allocation, "__get_free_pages(GFP_KERNEL | __GFP_ZERO, RICHTAP_MMAP_PAGE_ORDER)")
    source.write_text(text + '\n#ifdef AAC_RICHTAP\n#include "' + header.name + '"\n#endif\n')


def apply_nx809j_richtap_stop(module):
    """Stage the stop worker and initialize its separate work item."""
    source, header = module / "haptic_hv.c", module / "haptic_hv.h"
    text, declarations = source.read_text(), header.read_text()
    field = "\tstruct work_struct haptic_rtp_work;"
    init = "\tINIT_WORK(&aw_haptic->haptic_rtp_work, rtp_work_proc);"
    anchor = "static int aac_init(struct aw_haptic *aw_haptic)"
    if (declarations.count(field) != 1 or text.count(init) != 1 or text.count(anchor) != 1):
        raise ValueError("Unexpected RichTap work layout")
    part = ROOT / "drivers/haptic_86938_review/nx809j_richtap_stop_work.h"
    if part.name in text or "richtap_stop_work;" in declarations:
        raise ValueError("Stop worker already staged")
    shutil.copyfile(part, module / part.name)
    declarations = declarations.replace(field, field + "\n\tstruct work_struct richtap_stop_work;")
    text = text.replace(anchor, '#include "' + part.name + '"\n\n' + anchor)
    text = text.replace(init, init + "\n\tINIT_WORK(&aw_haptic->richtap_stop_work, richtap_stop_work);")
    source.write_text(text)
    header.write_text(declarations)


def apply_nx809j_richtap_rtp_start(module):
    """Stage the isolated RTP start sequence for offline comparison."""
    source = module / "haptic_hv.c"
    header = ROOT / "drivers/haptic_86938_review/nx809j_richtap_rtp_start.h"
    text = source.read_text()
    if header.name in text or "richtap_rtp_start(" in text:
        raise ValueError("RTP start already staged")
    shutil.copyfile(header, module / header.name)
    source.write_text(text + '\n#ifdef AAC_RICHTAP\n#include "' + header.name + '"\n#endif\n')


def apply_nx809j_richtap_fifo(module):
    """Stage a bounded FIFO copy helper and initialize its cursor."""
    source, header = module / "haptic_hv.c", module / "haptic_hv.h"
    text, declarations = source.read_text(), header.read_text()
    field = "\tbool haptic_rtp_mode;"
    init = "\t\ttemp->kernel_next = aw_haptic->start_buf;"
    anchor = "static int aac_init(struct aw_haptic *aw_haptic)"
    if declarations.count(field) != 1 or text.count(init) != 1 or text.count(anchor) != 1:
        raise ValueError("Unexpected RichTap FIFO layout")
    part = ROOT / "drivers/haptic_86938_review/nx809j_richtap_fifo.h"
    if part.name in text or "richtap_current_buf;" in declarations:
        raise ValueError("FIFO helper already staged")
    shutil.copyfile(part, module / part.name)
    declarations = declarations.replace(field, field +
        "\n\tstruct mmap_buf_format *richtap_current_buf;\n\tu16 richtap_buf_offset;")
    text = text.replace(anchor, '#include "' + part.name + '"\n\n' + anchor)
    text = text.replace(init, init + "\n\t\taw_haptic->richtap_current_buf = aw_haptic->start_buf;"
                        "\n\t\taw_haptic->richtap_buf_offset = 0;")
    source.write_text(text)
    header.write_text(declarations)


def apply_nx809j_richtap_rtp_work(module):
    """Stage the isolated playback worker for comparison."""
    source = module / "haptic_hv.c"
    header = ROOT / "drivers/haptic_86938_review/nx809j_richtap_rtp_work.h"
    text = source.read_text()
    if header.name in text or "richtap_rtp_start.h" not in text or "richtap_fifo.h" not in text:
        raise ValueError("RichTap start and FIFO helpers must be staged first")
    shutil.copyfile(header, module / header.name)
    source.write_text(text + '\n#ifdef AAC_RICHTAP\n#include "' + header.name + '"\n#endif\n')


def apply_nx809j_richtap_simple_ioctl(module):
    """Stage the independently reviewed RichTap command subset."""
    source = module / "haptic_hv.c"
    header = ROOT / "drivers/haptic_86938_review/nx809j_richtap_simple_ioctl.h"
    text = source.read_text()
    if header.name in text:
        raise ValueError("Simple RichTap ioctl already staged")
    shutil.copyfile(header, module / header.name)
    source.write_text(text + '\n#ifdef AAC_RICHTAP\n#include "' + header.name + '"\n#endif\n')


def undefined(path):
    output = subprocess.check_output(["nm", "-u", str(path)], text=True)
    return {line.split()[-1] for line in output.splitlines()} - {"__this_module"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "test-python", "source-cache", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned source files")
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--nx809j-vbat", action="store_true", help="Use pinned AW8693X VBAT register definitions")
    variant.add_argument("--nx809j-chip-ops", action="store_true", help="Port selected pinned AW8693X operations")
    parser.add_argument("--nx809j-richtap-clean", action="store_true", help="Port the observed stock buffer reset")
    parser.add_argument("--nx809j-richtap-file-ops", action="store_true", help="Stage RichTap file callbacks without registration")
    parser.add_argument("--nx809j-richtap-mmap", action="store_true", help="Stage the mmap callback and zero backing pages")
    parser.add_argument("--nx809j-richtap-stop", action="store_true", help="Stage the RichTap stop worker")
    parser.add_argument("--nx809j-richtap-rtp-start", action="store_true", help="Stage the RichTap RTP start sequence")
    parser.add_argument("--nx809j-richtap-fifo", action="store_true", help="Stage bounded RichTap FIFO copying")
    parser.add_argument("--nx809j-richtap-rtp-work", action="store_true", help="Stage the RichTap playback worker")
    parser.add_argument("--nx809j-richtap-simple-ioctl", action="store_true", help="Stage selected RichTap ioctl commands")
    a = parser.parse_args()
    if a.nx809j_richtap_rtp_work and not (a.nx809j_richtap_fifo and a.nx809j_richtap_rtp_start):
        parser.error("--nx809j-richtap-rtp-work requires the FIFO and RTP start helpers")
    if a.nx809j_richtap_mmap and not a.nx809j_richtap_file_ops:
        parser.error("--nx809j-richtap-mmap requires --nx809j-richtap-file-ops")
    if a.nx809j_richtap_simple_ioctl and not a.nx809j_richtap_stop:
        parser.error("--nx809j-richtap-simple-ioctl requires --nx809j-richtap-stop")
    if sha(a.stock.read_bytes()) != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    out = a.output.resolve()
    out.mkdir()
    module = prepare_sources(a.source_cache.resolve(), out / "src", a.download)
    if a.nx809j_vbat:
        apply_nx809j_vbat(module)
    if a.nx809j_chip_ops:
        apply_nx809j_chip_ops(module)
    if a.nx809j_richtap_clean:
        apply_nx809j_richtap_clean(module)
    if a.nx809j_richtap_file_ops:
        apply_nx809j_richtap_file_ops(module)
    if a.nx809j_richtap_mmap:
        apply_nx809j_richtap_mmap(module)
    if a.nx809j_richtap_stop:
        apply_nx809j_richtap_stop(module)
    if a.nx809j_richtap_rtp_start:
        apply_nx809j_richtap_rtp_start(module)
    if a.nx809j_richtap_fifo:
        apply_nx809j_richtap_fifo(module)
    if a.nx809j_richtap_rtp_work:
        apply_nx809j_richtap_rtp_work(module)
    if a.nx809j_richtap_simple_ioctl:
        apply_nx809j_richtap_simple_ioctl(module)
    kernel_out = out / "kernel-out"
    shutil.copytree(a.kernel_out, kernel_out, symlinks=True)
    command = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(kernel_out),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
               "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(module), "haptic_86938.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "haptic_86938.o"
    with (out / "functions.json").open("w") as stream:
        subprocess.run([str(a.test_python.absolute()), str(ROOT / "tools/compare_ledtrig_functions.py"),
                        "--stock", str(a.stock.resolve()), "--candidate", str(candidate)],
                       stdout=stream, check=True)
    functions = json.loads((out / "functions.json").read_text())
    shared = [v for v in functions.values() if v["stock"] and v["candidate"]]
    def matches(field):
        return sum(v["direct_external_branches_match"] and v["stock"][field] == v["candidate"][field]
                   for v in shared)
    old, new = undefined(a.stock), undefined(candidate)
    report = {
        "state": "source_probe_only", "module_built": False, "device_test": False,
        "stock_sha256": STOCK_SHA, "candidate_object_sha256": sha(candidate.read_bytes()),
        "stock_functions": sum(bool(v["stock"]) for v in functions.values()),
        "candidate_functions": sum(bool(v["candidate"]) for v in functions.values()),
        "shared_function_names": len(shared), "raw_matches": matches("raw_sha256"),
        "normalized_matches": matches("normalized_internal_calls_sha256"),
        "stock_only_import_names": sorted(old - new), "candidate_only_import_names": sorted(new - old),
        "scope": "Object probe includes other Awinic chips and Oplus integration. Chip-family symbols are renamed for comparison. No module CRC or runtime validation.",
    }
    if a.nx809j_vbat:
        report["variant"] = "nx809j_vbat"
        report["scope"] += " VBAT uses the pinned AW8693X register definitions."
    if a.nx809j_chip_ops:
        report["variant"] = "nx809j_chip_ops"
        report["scope"] += " Selected operations use the pinned AW8693X source."
    if a.nx809j_richtap_clean:
        report["richtap_clean"] = "stock_buffer_reset_port"
    if a.nx809j_richtap_file_ops:
        report["richtap_file_ops"] = "callbacks_only_unregistered"
    if a.nx809j_richtap_mmap:
        report["richtap_mmap"] = "callback_only_zeroed_allocation"
    if a.nx809j_richtap_stop:
        report["richtap_stop"] = "worker_initialized_not_scheduled"
    if a.nx809j_richtap_rtp_start:
        report["richtap_rtp_start"] = "isolated_callback_unregistered"
    if a.nx809j_richtap_fifo:
        report["richtap_fifo"] = "bounded_helper_initialized_not_called"
    if a.nx809j_richtap_rtp_work:
        report["richtap_rtp_work"] = "isolated_worker_not_scheduled"
    if a.nx809j_richtap_simple_ioctl:
        report["richtap_simple_ioctl"] = "isolated_command_subset_unregistered"
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("state", "shared_function_names", "raw_matches", "normalized_matches")}))


if __name__ == "__main__":
    main()
