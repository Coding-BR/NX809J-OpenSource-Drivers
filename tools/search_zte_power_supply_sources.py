#!/usr/bin/env python3
"""Inventory public GitHub repositories for the ZTE power-supply header.

Searches two repository queries and checks one exact path in each default branch.
No authentication or device access is required.
"""
import argparse
from datetime import datetime, timezone
import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "NX809J-source-audit"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()


def inspect(item):
    repo, branch = item
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/include/linux/zte_power_supply.h"
    result = {"repo": repo, "branch": branch, "url": url}
    try:
        data = fetch(url)
        result.update(status="found" if b"struct zte_power_supply" in data else "different",
                      sha256=hashlib.sha256(data).hexdigest())
    except urllib.error.HTTPError as error:
        result["status"] = "not_found" if error.code == 404 else f"http_{error.code}"
    except (OSError, TimeoutError) as error:
        result.update(status="error", error=str(error))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    queries = ["android_kernel_nubia", "android_kernel_zte"]
    repos = {}
    for query in queries:
        url = f"https://api.github.com/search/repositories?q={query}&per_page=50&sort=updated"
        data = json.loads(fetch(url))
        for item in data["items"]:
            repos[item["full_name"]] = item["default_branch"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(inspect, sorted(repos.items())))
    report = {"collected_utc": datetime.now(timezone.utc).isoformat(), "queries": queries, "scope": "First 50 results per query, sorted by updated",
              "path": "include/linux/zte_power_supply.h", "results": results}
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Checked {len(results)} repositories, found {sum(r['status'] == 'found' for r in results)} headers")


if __name__ == "__main__":
    main()
