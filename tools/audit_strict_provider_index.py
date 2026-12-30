#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the strict provider index, source hashes and comparison evidence."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project_path(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("Path outside project: " + value)
    return path


def main():
    index = json.loads((ROOT / "validation/strict-provider-upgrades/index.json").read_text())
    errors = []
    for name, entry in index.items():
        try:
            report_path = project_path(entry["report"])
            if digest(report_path) != entry["report_sha256"]:
                raise ValueError("Report hash mismatch")
            report = json.loads(report_path.read_text())
            if (report.get("state") != "offline_source_match"
                    or report.get("matching_raw_functions") != report.get("function_count")
                    or not all(report.get(key) for key in (
                        "versions_match", "exports_match", "normalized_runtime_match",
                        "dependencies_match"))):
                raise ValueError("Report does not meet strict criteria")
            reference = project_path(entry["reference"])
            config = json.loads((reference / "diagnostic.json").read_text())
            if config["stock_sha256"] != report["stock_sha256"]:
                raise ValueError("Stock hash mismatch")
            if not project_path(entry["source_evidence"]).is_file():
                raise ValueError("Missing source evidence")
            comparisons = project_path(entry["comparisons"])
            if not all((comparisons / file).is_file() for file in ("functions.json", "runtime.json")):
                raise ValueError("Missing comparison")
            functions = json.loads((comparisons / "functions.json").read_text())
            matches = sum(bool(item["stock"] and item["candidate"]
                               and item["direct_external_branches_match"]
                               and item["stock"]["raw_sha256"] == item["candidate"]["raw_sha256"])
                          for item in functions.values())
            if matches != report["matching_raw_functions"] or len(functions) != report["function_count"]:
                raise ValueError("Function evidence mismatch")
            runtime = json.loads((comparisons / "runtime.json").read_text())
            if any(runtime[key] != report[key] for key in ("stock_sha256", "candidate_sha256")):
                raise ValueError("Runtime evidence hash mismatch")
            if report.get("runtime_comparison_method") == "symbol_order":
                runtime_match = json.loads((comparisons / "symbol-order-runtime.json").read_text())["match"]
            else:
                runtime_match = runtime["object_normalized_match"]
            if not runtime_match:
                raise ValueError("Runtime evidence mismatch")
            for source in json.loads((reference / "sources.json").read_text()):
                if digest(project_path(source["path"])) != source["sha256"]:
                    raise ValueError("Source hash mismatch: " + source["path"])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append({"module": name, "error": str(exc)})
    print(json.dumps({"providers": len(index), "errors": errors}, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
