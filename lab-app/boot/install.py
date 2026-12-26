#!/usr/bin/env python3
"""Install or remove the standalone Magisk boot helper for NX809J Lab."""
import argparse
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import uuid

TARGET = "/data/adb/service.d/nx809j-lab-boot.sh"
MARKER = "NX809J Lab boot helper v1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "remove"))
    args = parser.parse_args()
    fallback = Path.home() / "Android/Sdk/platform-tools/adb"
    adb = shutil.which("adb") or (str(fallback) if fallback.exists() else None)
    if not adb:
        parser.error("adb not found")

    def run(*parts):
        subprocess.run([adb, *parts], check=True, timeout=30)

    def root(command):
        run("shell", "su -c " + shlex.quote(command))

    target = shlex.quote(TARGET)
    # Refuse to replace or remove an unrelated file.
    guard = (f'if [ -e {target} ] && ! grep -Fq "{MARKER}" {target}; '
             'then echo "Unrecognized existing helper; refusing" >&2; exit 1; fi; ')
    if args.action == "remove":
        root(guard + f"rm -f {target}")
        print("Boot helper removed.")
        return

    remote = "/data/local/tmp/nx809j-lab-" + uuid.uuid4().hex + ".sh"
    stage = "/data/adb/service.d/.nx809j-lab-" + uuid.uuid4().hex
    source = Path(__file__).with_name("nx809j-lab-boot.sh")
    try:
        run("push", str(source), remote)
        root(guard + f'test -d /data/adb/service.d && cp {remote} {stage} && '
             f'chmod 700 {stage} && mv -f {stage} {target}')
    finally:
        subprocess.run([adb, "shell", "rm", "-f", remote], timeout=10, check=False)
        subprocess.run([adb, "shell", "su -c " + shlex.quote(f"rm -f {stage}")],
                       timeout=10, check=False)
    print("Boot helper installed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
