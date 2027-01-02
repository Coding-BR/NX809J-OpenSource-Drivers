#!/usr/bin/env python3
"""Index existing offline reports by original module hash without changing live status."""
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RANK = {
    "no_indexed_candidate": 0,
    "partial_report": 1,
    "legacy_normalized_report": 2,
    "legacy_strict_report": 3,
    "offline_match_with_stock_provider": 4,
    "offline_match_with_partial_provider": 4,
    "source_linked_crc_mismatch": 4,
    "offline_match_source_crc": 5,
}


def classify(report):
    if report.get("state") == "partial_offline" and report.get("export_versions_match") is False:
        return "partial_report"
    # A source-linked consumer still depends on the unsafe stock-trace QRTR
    # diagnostic. Keep it outside the unrestricted source-CRC category.
    if (report.get("state") == "offline_source_linked_diagnostic"
            and report.get("normalized_runtime_match") is True
            and report.get("provider_limitations")
            and report.get("matching_function_bytes") == report.get("function_count")
            and report.get("function_count", 0) > 0):
        return "offline_match_with_partial_provider"
    if (report.get("core_provider") == "candidate_diagnostic"
            and report.get("runtime_match") is True
            and report.get("layout_match") is True
            and report.get("import_versions_match") is True
            and report.get("matching_raw_functions") == report.get("function_count")
            and report.get("function_count", 0) > 0):
        return "offline_match_with_partial_provider"
    if report.get("normalized_runtime_match") is True:
        counts = report.get("provider_counts", {})
        states = report.get("module_provider_states", {})
        if any(state in ("partial_diagnostic", "offline_match_with_partial_provider") for state in states.values()):
            return "offline_match_with_partial_provider"
        if counts and set(counts) <= {"source_built_kernel", "source_built_module_export", "diagnostic_stock_kernel_crc"} and "diagnostic_stock_kernel_crc" in counts:
            return "offline_match_with_stock_provider"
        if counts and set(counts) <= {"source_built_kernel", "source_built_module_export"}:
            return "offline_match_source_crc"
        if counts and set(counts) <= {"source_built_kernel", "stock_provider", "source_probe_and_stock_provider", "source_type_probe_and_stock_provider"}:
            return "offline_match_with_stock_provider"
        return "partial_report"
    if (report.get("object_normalized_match") is True
            and report.get("versions_match") is True
            and report.get("exports_match") is True):
        if report.get("strict_runtime_match") is True:
            return "legacy_strict_report"
        return "legacy_normalized_report"
    return "partial_report"


def load_source_probes(root, inventory):
    """Load explicitly selected partial probes with a verified stock hash."""
    manifest = root / "validation/source-probe-index.json"
    if not manifest.exists():
        return []
    entries = json.loads(manifest.read_text())
    if (not isinstance(entries, list) or not all(isinstance(x, str) for x in entries)
            or len(entries) != len(set(entries))):
        raise ValueError("Invalid source probe index")
    probes = []
    for relative in entries:
        path = Path(relative)
        if (path.is_absolute() or ".." in path.parts or not path.parts
                or path.parts[0] != "validation" or path.name != "report.json"):
            raise ValueError("Invalid source probe path")
        report = json.loads((root / path).read_text())
        stock = report.get("stock_sha256")
        candidate = report.get("candidate_object_sha256")
        if (report.get("state") != "source_probe_only" or stock not in inventory
                or not isinstance(candidate, str) or not re.fullmatch(r"[0-9a-f]{64}", candidate)):
            raise ValueError("Invalid source probe report: " + relative)
        probes.append((stock, "partial_report", path.as_posix()))
    return probes


def load_source_chain_reviews(root, inventory):
    """Index source-linked comparisons with an explicitly unresolved direct CRC."""
    manifest = root / "validation/source-chain-index.json"
    if not manifest.exists():
        return []
    paths = json.loads(manifest.read_text())
    if (not isinstance(paths, list) or not all(isinstance(x, str) for x in paths)
            or len(paths) != len(set(paths))):
        raise ValueError("Invalid source chain index")
    result = []
    for relative in paths:
        path = Path(relative)
        if (path.is_absolute() or not path.parts or ".." in path.parts
                or path.parts[0] != "validation" or path.name != "report.json"):
            raise ValueError("Invalid source chain report path")
        report = json.loads((root / path).read_text())
        stock, candidate = report.get("stock_sha256"), report.get("candidate_sha256")
        exports = report.get("generated_exports", {})
        stock_exports = report.get("stock_exports", {})
        mismatch = (bool(report.get("import_crc_differences")) or
                    (bool(exports) and set(exports) == set(stock_exports)
                     and any(crc != stock_exports[n] for n, crc in exports.items())))
        if (stock not in inventory or not isinstance(candidate, str) or not re.fullmatch(r"[0-9a-f]{64}", candidate)
                or report.get("state") != "partial_diagnostic" or not mismatch
                or report.get("normalized_runtime_match") is not True
                or not report.get("function_count")
                or report.get("matching_raw_functions") != report["function_count"]):
            raise ValueError("Invalid source chain comparison: " + relative)
        result.append((stock, "source_linked_crc_mismatch", path.as_posix()))
    return result


def main():
    inventory = {}
    for name in ("vendor_dlkm.csv", "vendor_boot_only.csv"):
        with (ROOT / "inventory" / name).open(newline="") as stream:
            for row in csv.DictReader(stream):
                sha = row["sha256"]
                if sha in inventory:
                    raise ValueError("Duplicate inventory hash: " + sha)
                inventory[sha] = (row["file"], name.removesuffix(".csv"))
    with (ROOT / "inventory/reconstruction-status.csv").open(newline="") as stream:
        snapshot = {row["file"]: row["state"] for row in csv.DictReader(stream)}
    reports = {sha: [] for sha in inventory}
    export_matches = {}
    strict_reports = set()
    for path in sorted((ROOT / "validation").glob("*candidate.json")):
        report = json.loads(path.read_text())
        if not isinstance(report, dict):
            continue
        sha = report.get("stock_sha256")
        if isinstance(sha, str) and sha in reports:
            relative = str(path.relative_to(ROOT))
            if report.get("state") in ("offline_source_match", "offline_source_linked_diagnostic"):
                strict_reports.add(relative)
            count = report.get("matching_export_count", 0)
            export_matches[relative] = count if isinstance(count, int) else 0
            reports[sha].append((classify(report), relative))
    # Older trials use several naming conventions. Index a conservative
    # partial record when no candidate-named report exists for the same stock.
    fallback = {sha: [] for sha, entries in reports.items() if not entries}
    suffixes = ("-trial.json", "-offline-review.json", "-partial.json", "-review.json",
                "-clean-build.json", "-offline-runtime.json", "-partial-runtime.json",
                "-offline-versions.json", "-current-versions.json")
    for path in sorted((ROOT / "validation").glob("*.json")):
        priority = next((i for i, suffix in enumerate(suffixes) if path.name.endswith(suffix)), None)
        if priority is None:
            continue
        report = json.loads(path.read_text())
        if not isinstance(report, dict):
            continue
        stock, candidate = report.get("stock_sha256"), report.get("candidate_sha256")
        if (isinstance(stock, str) and stock in fallback and isinstance(candidate, str)
                and re.fullmatch(r"[0-9a-f]{64}", candidate)):
            fallback[stock].append((priority, str(path.relative_to(ROOT))))
    for sha, entries in fallback.items():
        if entries:
            reports[sha].append(("partial_report", min(entries)[1]))
    for sha, state, relative in load_source_probes(ROOT, inventory):
        if not any(path == relative for _, path in reports[sha]):
            reports[sha].append((state, relative))
    for sha, state, relative in load_source_chain_reviews(ROOT, inventory):
        reports[sha].append((state, relative))
    output = []
    for sha, (name, origin) in sorted(inventory.items(), key=lambda item: item[1][0]):
        evidence = sorted(reports[sha], key=lambda item: (
            -RANK[item[0]], item[1] not in strict_reports, -export_matches.get(item[1], 0), item[1]))
        state, path = evidence[0] if evidence else ("no_indexed_candidate", "")
        output.append((name, sha, origin, snapshot.get(name, ""), state, path, len(evidence)))
    target = ROOT / "inventory/offline-progress.csv"
    with target.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("file", "sha256", "inventory", "historical_device_state",
                         "offline_report_state", "best_report", "report_count"))
        writer.writerows(output)
    from collections import Counter
    print(f"{len(output)} original modules")
    print(dict(sorted(Counter(row[4] for row in output).items())))


if __name__ == "__main__":
    main()
