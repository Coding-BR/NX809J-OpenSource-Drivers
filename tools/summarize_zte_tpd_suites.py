#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize a completed touchscreen audit and its per-suite evidence."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_zte_tpd_partial import SUITES


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reports", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    trial = json.loads((a.reports / "trial.json").read_text())
    if not all(trial["checks"].values()) or trial["approved_for_installation"]:
        raise SystemExit("Expected a passing scoped audit with installation still unapproved")
    suites, exceptions = {}, {}
    expected = dict(SUITES)
    for name, count in (('resume-state', 409), ('touch-boundaries', 486), ('read-flash', 5472), ('read-boot-layout', 3360), ('report-bits', 6720), ('report-fields', 27120), ('report-global-fields', 43720), ('report-special', 43776)):
        if (a.reports / ('zte-tpd-' + name + '.json')).exists():
            expected[name] = count
    for name, count in sorted(expected.items()):
        path = a.reports / ("zte-tpd-" + name + ".json")
        data = json.loads(path.read_text())
        if (data["case_count"] != count or data["passed"] != count
                or data["device_access"] is not False
                or any(data[k] != trial[k] for k in ("stock_sha256", "candidate_sha256"))):
            raise SystemExit("Invalid suite: " + name)
        suites[name] = {"cases": count, "report_sha256": sha(path)}
        if not data["match"]:
            exceptions[name] = {k: data[k] for k in (
                "exact_matches", "cleanup_differences", "initialization_differences",
                "unexpected_differences", "scope") if k in data}
    report = {"stock_sha256": trial["stock_sha256"], "candidate_sha256": trial["candidate_sha256"],
              "cases": sum(s["cases"] for s in suites.values()), "suites": suites,
              "audit_checks": len(trial["checks"]), "accepted_scoped_differences": exceptions,
              "trial_status": trial["status"], "approved_for_installation": False,
              "scope": "Counts include simulated scenarios and static checks, with documented differences. "
                       "They are not a measure of full functional equivalence."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Summarized {len(suites)} suites and {report['cases']} cases")


if __name__ == "__main__":
    main()
