#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the proposed zlog_test initialization error unwind in ARM64 emulation."""
import argparse
import hashlib
import json
from pathlib import Path

from test_zlog_test_lifetime import LifetimeModule


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = LifetimeModule(a.stock), LifetimeModule(a.candidate)
    results = {}
    cases = [(f"allocation_{i}", {"fail_alloc": i}, 12) for i in range(5)]
    cases.append(("registration", {"fail_node": True}, 16))
    for name, options, error in cases:
        original, proposed = stock.lifetime(**options), candidate.lifetime(**options)
        assert original["init_return"] == 0, (name, original)
        assert proposed["init_return"] == (1 << 32) - error, (name, proposed)
        assert not proposed["allocated_after_exit"] and not proposed["pending_after_exit"]
        assert not proposed["callback_registered_after_exit"]
        assert proposed["destroy_calls"] == (options["fail_alloc"] if "fail_alloc" in options else 5)
        results[name] = {"stock": original, "candidate": proposed}
    original, proposed = stock.lifetime(), candidate.lifetime()
    assert original == proposed
    assert proposed["callback_registered_after_exit"]
    results["success_exit_still_unresolved"] = proposed
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "cases": results,
                      "scope": "Initialization error unwind only; successful unload remains unsafe. Mocked kernel services."},
                     indent=2))


if __name__ == "__main__":
    main()
