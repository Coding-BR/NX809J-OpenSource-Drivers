#!/usr/bin/env python3
"""Audit a locally signed candidate against an original without device access."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

from compare_ledtrig_functions import inspect
from sign_sensor_candidate import split_signature

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(*args):
    return subprocess.check_output(args, text=True).strip()

def versions(path):
    return {name: crc for crc, name in
            (line.split() for line in run("modprobe", "--show-modversions", str(path)).splitlines())}

def exports(path):
    result = subprocess.run(["modprobe", "--show-exports", str(path)], text=True, capture_output=True)
    if result.returncode and not (not result.stdout and "No data available" in result.stderr):
        raise RuntimeError(result.stderr)
    return sorted(result.stdout.splitlines())

def build_id(path):
    match = re.search(r"Build ID:\s*([0-9a-f]+)", run("readelf", "-n", str(path)))
    if not match:
        raise ValueError("Missing build ID")
    return match.group(1)

def verify_signature(candidate, certificate):
    payload, signature = split_signature(candidate.read_bytes())
    if not signature:
        raise ValueError("Missing module signature")
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "payload").write_bytes(payload)
        (d / "sig").write_bytes(signature)
        subprocess.run(["openssl", "cms", "-verify", "-binary", "-inform", "DER",
                        "-in", str(d / "sig"), "-content", str(d / "payload"),
                        "-certfile", str(certificate), "-nointern", "-CAfile",
                        str(certificate), "-purpose", "any", "-out", "/dev/null"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return payload

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "certificate", "runtime-result", "host-result"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--require-depends-match", action="store_true")
    p.add_argument("--abi-review-note", help="Record an unresolved external ABI declaration")
    p.add_argument("--export-abi-review-note", help="Record an unresolved export CRC difference")
    p.add_argument("--layout-result", type=Path, help="Verified reordered-layout comparison")
    a = p.parse_args()
    payload = verify_signature(a.candidate, a.certificate)
    stock_sha, candidate_sha = sha(a.stock.read_bytes()), sha(a.candidate.read_bytes())
    runtime = json.loads(a.runtime_result.read_text())
    if (runtime["stock_sha256"], runtime["candidate_sha256"]) != (stock_sha, candidate_sha):
        raise ValueError("Runtime report refers to different artifacts")
    layout_match = False
    if a.layout_result:
        layout = json.loads(a.layout_result.read_text())
        if (layout["stock_sha256"], layout["candidate_sha256"]) != (stock_sha, candidate_sha):
            raise ValueError("Layout report refers to different artifacts")
        layout_match = bool(layout["match"] and layout["checks"] and
                            all(layout["checks"].values()) and layout["unwind_functions"] > 0)
    old, new = versions(a.stock), versions(a.candidate)
    old_exports, new_exports = exports(a.stock), exports(a.candidate)
    old_export_map = {name: crc for crc, name in (line.split() for line in old_exports)}
    new_export_map = {name: crc for crc, name in (line.split() for line in new_exports)}
    export_differences = {
        name: {"stock": old_export_map.get(name), "candidate": new_export_map.get(name)}
        for name in sorted(old_export_map.keys() | new_export_map.keys())
        if old_export_map.get(name) != new_export_map.get(name)
    }
    scoped_exports = bool(a.export_abi_review_note and export_differences
                          and old_export_map.keys() == new_export_map.keys())
    host_result = a.host_result.read_text().strip()
    host_passed = host_result in (
        "PASS: 6 simulated QRTR SMD transmit checks",
        "PASS: 8 simulated Q6V5 PAS shutdown checks",
        "PASS: 544320 simulated QRTR Gunyah FIFO checks",
        "PASS: 25 simulated SPCOM ioctl size checks",
        "PASS: 15 simulated MPAM dispatch checks",
        "PASS: 21 simulated memshare allocation and client checks",
        "PASS: 12 simulated Gunyah console ID checks",
        "PASS: 8 simulated hardware fence handle checks",
        "PASS: 7 simulated HFI command buffer size checks",
        "PASS: 13 simulated WCD supply selection checks",
        "PASS: 7 simulated AW882xx binary parser checks",
        "PASS: 12 simulated SPSS event checks",
        "PASS: 1058 simulated IPCLITE FIFO checks",
        "PASS: 11 simulated IPCLITE message and host selection checks",
        "PASS: 21 simulated RMNET control lifecycle checks",
        "PASS: 6 simulated GENI UART transmit checks",
        "PASS: 6 simulated Bluetooth codec state checks",
        "PASS: 12 simulated Bluetooth SoundWire codec checks",
        "PASS: 8 simulated ADC channel table checks",
        "PASS: 13 simulated bandwidth conversion and mapping checks",
        "PASS: 6 simulated SPSS image size checks",
        "PASS: 9 simulated system statistics checks",
        "PASS: 5 simulated PMIC GLINK restart checks",
        "PASS: 11 simulated USB GSI packet and alternate setting checks",
        "PASS: 12 simulated USB CCID control checks",
        "PASS: 8 simulated USB QDSS endpoint checks",
        "PASS: 18 simulated USB cdev modem control checks",
        "PASS: 4099 simulated zsmalloc class and statistics checks",
        "PASS: 8 simulated CoreSight TPDM callback checks",
        "PASS: 12 simulated CoreSight CTI channel checks",
        "PASS: 18 simulated QMP combo mode and clock checks",
        "PASS: 8 simulated BAM DMA callback checks",
        "PASS: 10 simulated SLIMbus clock pause checks",
        "PASS: 11 simulated Qualcomm M31 PHY checks",
        "PASS: 8 simulated M31 USB PHY checks",
        "PASS: 6 simulated QMP USB PHY checks",
        "PASS: 8 simulated TLMM descriptor checks",
        "PASS: 8 simulated IPA late init checks",
        "PASS: 12 simulated QCOM GLINK memory and wakeup checks",
        "PASS: 12 simulated RMNET packet classification checks",
        "PASS: 5 simulated PDR listener checks",
        "PASS: 6 simulated QCOM LPM gate checks",
        "PASS: 6 simulated BCL voltage conversion checks",
        "PASS: 5 simulated dmesg time checks",
        "PASS: 3 simulated Gunyah recovery name checks",
        "PASS: 4 simulated CPUCP log level checks",
        "PASS: 3 simulated GLINK notification checks",
        "PASS: 4 simulated cache allocation transactions",
        "PASS: 8 simulated SLC filter checks",
        "PASS: 5 simulated LMH frequency lookup checks",
        "PASS: 4 simulated Gunyah trace availability checks",
        "PASS: 9 simulated debug clock table checks",
        "PASS: 6 simulated QPTF aggregation checks",
        "PASS: 5 simulated QPT decoding and getter checks",
        "PASS: 5 simulated PDT shared data checks",
        "PASS: 6 simulated SDEI callback checks",
        "PASS: 6 simulated LPM statistics copy checks",
        "PASS: 7 simulated CPUSS telemetry checks",
        "PASS: battery thermistor tables and threshold checks",
        "PASS: 8 simulated memory segment checks",
        "PASS: 4 simulated QFPROM read checks",
        "PASS: 7 simulated AMOLED panel event checks",
        "PASS: 7 simulated CNSS pool table checks",
        "PASS: 7 offline heap memory QMI schema checks",
        "PASS: 6 simulated RDBG block map checks",
        "PASS: 6 simulated vibrator voltage checks",
        "PASS: 6 simulated AMOLED spur capability checks",
        "PASS: 6 simulated PMIC interrupt type checks",
        "PASS: 6 simulated USB emulation PHY checks",
        "PASS: 5 simulated ramoops property checks",
        "PASS: 3 simulated PMIC ECID formatting checks",
        "PASS: 2 simulated LLCC SCMI dispatch checks",
        "PASS: 4 simulated UIO mapping index checks",
        "PASS: 10 simulated fixed regulator checks",
        "PASS: 4 simulated CDSP DCVS reporting checks",
        "PASS: 10 simulated GLINK SPSS FIFO checks",
        "PASS: 12 simulated CPU frequency cooling checks",
        "PASS: 9 simulated userspace cooling checks",
        "PASS: 10 simulated CPU hotplug cooling checks",
        "PASS: 6 simulated LPASS RX ear mode checks",
        "PASS: 4 simulated hwmon attribute base checks",
        "PASS: 5 simulated WCD calibration lookup checks",
        "PASS: 8 simulated MBHC button mask checks",
        "PASS: 6 simulated LPASS Bluetooth vote checks",
        "PASS: 7 simulated SoundWire haptics register checks",
        "PASS: 8 simulated SoundWire clock divider checks",
        "PASS: 6 simulated QMP port mapping checks",
        "PASS: 5 simulated SDCA entity label checks",
        "PASS: 6 simulated CDC clock vote checks",
        "PASS: 5 simulated LPASS device matching checks",
        "PASS: 8 simulated LPASS path parsing checks",
        "PASS: 5 simulated LPASS interpolator register checks",
        "PASS: 9 simulated audio DMA lookup checks",
        "PASS: 8 simulated WCD939x clock mode checks",
        "PASS: 8 simulated WCD938x clock mode checks",
        "PASS: 6 simulated WCD9378 clock mode checks",
        "PASS: 4 simulated audio packet handle checks",
        "PASS: 29 simulated LPI drive strength checks",
        "PASS: 7 simulated audio notifier routing checks",
        "PASS: 6 simulated audio PRM control checks",
        "PASS: 13 simulated GPR state checks",
        "PASS: 8 simulated RMNET fragment matching checks",
        "PASS: 2304 simulated RMNET CPU mask checks",
        "PASS: 7 simulated RMNET memory pool checks",
        "PASS: 24 simulated RMNET priority checks",
        "PASS: 12 simulated RMNET offload protocol checks",
        "PASS: 6 simulated RMNET QUIC port checks",
        "PASS: 6 simulated RMNET TCP option checks",
        "PASS: 12 simulated RMNET scheduler checks",
        "PASS: 13 simulated MMRM voltage level checks",
        "PASS: 8 simulated CNSS IPC file context checks",
        "qcom_rng: 10 host scenarios passed",
        "PASS: 10 simulated eUSB2 repeater checks",
        "PASS: 8 simulated GPU bandwidth hint checks",
        "PASS: 12 simulated external display validation checks",
        "PASS: 256 simulated SLIM port classification checks",
        "PASS: 5 simulated SCM dispatch checks",
        "PASS: 7 simulated Bluetooth regulator status checks",
        "PASS: 5 simulated protection-domain registration checks",
        "PASS: 12 simulated QMI schema checks",
        "PASS: 10 ARM64 MPP compatible and pin-count checks",
        "PASS: 10 simulated Qualcomm PON checks",
        "PASS: 6 simulated Qualcomm SMD checks",
        "PASS: 5 simulated speculative fence checks",
        "PASS: 6 simulated SDCA address checks",
        "PASS: 4 simulated SmartPA status checks",
        "PASS: 4 simulated sound event lookup checks",
        "PASS: 5 simulated audio PDR checks",
        "PASS: 4 simulated WCD939x notification checks",
        "PASS: 4 simulated USB repeater reference checks",
        "PASS: 18 simulated USB redriver callback checks",
        "PASS: 4 offline WLAN QMI schema checks",
        "PASS: 6 simulated SMEM ring space checks",
        "PASS: 6 simulated CNSS command registration checks",
        "PASS: 6 simulated CNSS utility state checks",
        "PASS: 6 simulated QBT region boundary checks",
        "PASS: 12 simulated SoundWire register boundary checks",
        "PASS: 2 simulated MSM stub registration checks",
        "PASS: 8 simulated SoundWire dispatch checks",
        "PASS: 4 simulated ADSP loader control checks",
        "PASS: 2 simulated HDMI control metadata checks",
        "PASS: 5 simulated SWR DMIC control checks",
        "PASS: 17 simulated QCrypto byte conversion checks",
        "PASS: 3 simulated QRNG control checks",
        "PASS: 6 simulated thermal hook checks",
        "PASS: 12 simulated panel notifier checks",
        "PASS: 7 simulated DDR cooling checks",
        "PASS: 16 simulated devfreq cooling checks",
        "PASS: 105 simulated PCIe PDC checks",
        "PASS: 15 simulated microdump collector checks",
        "PASS: 18 simulated OCP notifier checks",
        "PASS: 14 simulated Glink ADC checks",
        "PASS: 13 simulated QRTR MHI checks",
        "PASS: 12 simulated MHI UCI checks",
        "PASS: 11 simulated QMI cooling checks",
        "PASS: 7 simulated MHI satellite status checks",
        "PASS: 8 simulated QMI decoding checks",
        "PASS: 10 simulated QMI thermal callback checks",
        "PASS: 19 simulated FDCVS profile checks",
        "PASS: 337 simulated voltage adjustment checks",
        "PASS: 349 simulated voltage adjustment checks",
        "PASS: 6 simulated LLCC EDAC IRQ checks",
        "PASS: 8 simulated LPG frequency checks",
        "PASS: 18 simulated dynamic hardware trip checks",
        "PASS: 12 simulated Adreno read-only governor checks",
        "PASS: 12 simulated Q6 notifier checks",
        "PASS: 17 simulated TMECom request checks",
        "PASS: 15 simulated QCE capability checks",
        "PASS: 22 simulated QCE device validation checks",
        "PASS: 8 simulated TZ log delimiter checks",
        "PASS: 10 simulated SMMU proxy message checks",
        "PASS: 12 simulated sysmon schema checks",
        "PASS: 12 simulated sys-pm driver table checks",
        "PASS: 12 simulated PMIC GLINK debug layout checks",
        "PASS: 12 simulated charger ulog layout checks",
        "PASS: 12 simulated altmode GLINK layout checks",
        "PASS: 12 simulated battery GLINK layout checks",
        "PASS: 14 simulated remoteproc minidump layout checks",
        "PASS: 12 simulated UCSI GLINK layout checks",
        "PASS: 13 simulated Sysmon layout checks",
        "PASS: 12 simulated Qualcomm stats layout checks",
    )
    stock_magic = run("modinfo", "-F", "vermagic", str(a.stock))
    candidate_magic = run("modinfo", "-F", "vermagic", str(a.candidate))
    # kernel/module/version.c same_magic() ignores the release prefix with CRCs.
    magic_flags_match = bool(old and new and stock_magic.partition(" ")[2] ==
                             candidate_magic.partition(" ")[2])
    stock_depends = run("modinfo", "-F", "depends", str(a.stock))
    candidate_depends = run("modinfo", "-F", "depends", str(a.candidate))
    depends_match = set(filter(None, stock_depends.split(","))) == set(filter(None, candidate_depends.split(",")))
    sf, cf = inspect(a.stock), inspect(a.candidate)
    matching = [name for name in sorted(sf.keys() & cf.keys())
                if sf[name]["raw_sha256"] == cf[name]["raw_sha256"]]
    report = {
        "status": ("OFFLINE_SCOPED_MATCH" if scoped_exports else
                   "OFFLINE_MATCH_ABI_REVIEW" if a.abi_review_note else
                   "OFFLINE_LAYOUT_MATCH" if layout_match else
                   "OFFLINE_RUNTIME_MATCH")
                  if old == new and (old_exports == new_exports or scoped_exports) and magic_flags_match and host_passed
                  and (depends_match or not a.require_depends_match)
                  and (runtime["object_normalized_match"] or layout_match) and len(matching) == len(sf) == len(cf)
                  else "REVIEW_REQUIRED",
        "abi_review_note": a.abi_review_note,
        "export_abi_review_note": a.export_abi_review_note,
        "export_differences": export_differences,
        "stock_sha256": stock_sha, "candidate_signed_sha256": candidate_sha,
        "candidate_payload_sha256": sha(payload), "certificate_sha256": sha(a.certificate.read_bytes()),
        "stock_build_id": build_id(a.stock), "candidate_build_id": build_id(a.candidate),
        "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
        "stock_vermagic": stock_magic, "candidate_vermagic": candidate_magic,
        "stock_depends": stock_depends, "candidate_depends": candidate_depends,
        "depends_match": depends_match,
        "vermagic_flags_match_with_crcs": magic_flags_match,
        "release_string_equal": stock_magic == candidate_magic,
        "stock_versions": old, "candidate_versions": new, "versions_match": old == new,
        "exports_match": old_exports == new_exports, "export_entries": len(old_exports),
        "version_entries": len(old), "cms_verified": True,
        "strict_runtime_match": runtime["match"],
        "object_normalized_match": runtime["object_normalized_match"],
        "layout_normalized_match": layout_match,
        "stock_functions": len(sf), "candidate_functions": len(cf),
        "matching_function_bytes": len(matching), "matching_functions": matching,
        "host_result": host_result, "host_passed": host_passed,
        "device_writes": False, "kernel_acceptance_tested": False, "hardware_tested": False,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if report["status"] == "REVIEW_REQUIRED":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
