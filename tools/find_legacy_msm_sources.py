#!/usr/bin/env python3
"""Find name-based leads in pinned public Android MSM directories."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import re
import urllib.error
import urllib.request

REVISION = "67e8fd9e7d595f3edbf9a28fc380b083b1cc2953"
DIRECTORIES = (
    "drivers/soc/qcom", "drivers/thermal", "drivers/thermal/qcom",
    "drivers/power/supply", "drivers/power/supply/qcom", "drivers/iio/adc",
    "drivers/input/misc", "drivers/remoteproc", "drivers/rpmsg", "drivers/spmi",
    "drivers/usb/gadget/function", "drivers/usb/phy", "drivers/usb/host",
    "drivers/phy/qualcomm", "drivers/clk/qcom", "drivers/misc",
    "drivers/platform/msm", "drivers/cpufreq", "drivers/devfreq",
    "drivers/devfreq/governor", "drivers/memory", "drivers/virt/gunyah",
    "drivers/hwtracing/coresight", "drivers/hwmon", "drivers/regulator",
    "drivers/regulator/qcom", "drivers/soc/qcom/qdsp6v2",
)


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.lower().removesuffix(".ko").removesuffix(".c"))


def variants(name):
    result = {key(name)}
    for prefix in ("qcom", "qti", "msm"):
        if key(name).startswith(prefix):
            result.add(key(name)[len(prefix):])
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    with open(a.inventory, newline="") as f:
        modules = [r["file"] for r in csv.DictReader(f)
                   if r["state"] not in ("offline_match", "device_coding_br_live")]
    def listing(directory):
        url = f"https://android.googlesource.com/kernel/msm/+/{REVISION}/{directory}?format=JSON"
        try:
            with urllib.request.urlopen(url, timeout=25) as f:
                data = f.read()
            return directory, json.loads(data[5:])["entries"], None
        except urllib.error.HTTPError as e:
            return directory, [], f"HTTP {e.code}"
        except Exception as e:
            return directory, [], type(e).__name__
    matches, errors = [], []
    with ThreadPoolExecutor(max_workers=10) as pool:
        for directory, entries, error in pool.map(listing, DIRECTORIES):
            if error:
                errors.append({"directory": directory, "error": error})
            for entry in entries:
                filename = entry["name"]
                if entry["type"] != "blob" or not filename.endswith(".c"):
                    continue
                for module in modules:
                    if variants(module) & variants(filename):
                        path = f"{directory}/{filename}"
                        matches.append({"module": module, "path": path,
                            "url": f"https://android.googlesource.com/kernel/msm/+/{REVISION}/{path}",
                            "git_blob": entry["id"]})
    report = {"revision": REVISION, "scope": "Name-based leads only, selected directories; no functional claims.",
              "directories": list(DIRECTORIES), "listing_errors": errors,
              "matches": sorted(matches, key=lambda x: (x["module"], x["path"]))}
    with open(a.output, "w") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"{len(matches)} paths for {len({r['module'] for r in matches})} modules")


if __name__ == "__main__":
    main()
