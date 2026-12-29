#!/usr/bin/env python3
"""Compare the real ARM64 standard MAC-file fallback with synthetic services."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from test_qcacld3_mac_arm64 import Emulator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    cases = {
        "missing": None,
        "empty": b"",
        "one": b"Intf0MacAddress=021122334455\nEND\n",
        "two": b"Intf0MacAddress=021122334455\nIntf1MacAddress=061122334466\nEND\n",
        "whitespace_crlf": b" # comment\r\n Intf0MacAddress = 021122334455 \r\n END\r\n",
        "no_final_newline": b"Intf0MacAddress=021122334455",
        "zero": b"Intf0MacAddress=000000000000\nEND\n",
        "bad_hex": b"Intf0MacAddress=02112233GG55\nEND\n",
        "bad_second": b"Intf0MacAddress=021122334455\nIntf1MacAddress=06112233GG66\nEND\n",
        "short_value": b"Intf0MacAddress=021122\nEND\n",
        "comments_only": b"# comment\nEND\n",
        "no_separator": b"Intf0MacAddress021122334455\nEND\n",
        "allocation_failure": b"Intf0MacAddress=021122334455\nEND\n",
        "custom_failure": b"Intf0MacAddress=021122334455\nEND\n",
    }
    for count in (6, 7, 8):
        cases[f"{count}_addresses"] = b"".join(
            f"Intf{i}MacAddress=0211223344{i:02x}\n".encode()
            for i in range(count)
        ) + b"END\n"
    units = [Emulator(path) for path in (args.stock, args.candidate)]
    results = {}
    for name, data in cases.items():
        case = {"input": None, "standard_input": data, "capture_addresses": True}
        if name == "allocation_failure":
            case["alloc_fail"] = True
        if name == "custom_failure":
            case["custom_status"] = 16
        stock, candidate = (unit.run(case) for unit in units)
        if name in ("one", "two", "whitespace_crlf", "no_final_newline"):
            assert stock["status"] == candidate["status"] == 0, name
            assert stock["provisioned"] == candidate["provisioned"] == "021122334455", name
        results[name] = {
            "stock": stock,
            "candidate": candidate,
            "status_matches": stock["status"] == candidate["status"],
            "addresses_match": stock["address_bytes"] == candidate["address_bytes"],
            "count_matches": stock["count"] == candidate["count"],
            "events_match": stock["events"] == candidate["events"],
        }
        assert all(results[name][key] for key in
                   ("status_matches", "addresses_match", "count_matches", "events_match")), name

    def digest(path):
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()

    print(json.dumps({
        "scope": "ARM64 hdd_update_mac_config standard wlan_mac.bin fallback",
        "stock_sha256": digest(args.stock),
        "candidate_sha256": digest(args.candidate),
        "limitations": [
            "Only the selected function executes; firmware, memory services, hex2bin, MAC population and SME are mocked.",
            "Context offsets are inferred and the stack starts zeroed.",
            "The first 42 provisioned bytes are captured. No kernel, firmware or hardware is exercised.",
        ],
        "cases": results,
    }, indent=2))


if __name__ == "__main__":
    main()
