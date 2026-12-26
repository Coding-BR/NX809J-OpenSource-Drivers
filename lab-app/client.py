#!/usr/bin/env python3
"""USB client for the NX809J Lab local socket."""
import argparse
import json
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", help="ADB device serial")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    sample = commands.add_parser("sample", help="Read physical sensor events")
    sample.add_argument("sensor", choices=("both", "accel", "gyro"))
    sample.add_argument("--seconds", type=int, default=5, choices=range(1, 11))
    p = commands.add_parser("read", help="Read a known attribute")
    p.add_argument("group", choices=("original", "probe"))
    p.add_argument("sensor", choices=("gyro", "accel"))
    p.add_argument("field", choices=("enable", "x", "y", "z"))
    args = parser.parse_args()
    fallback = Path.home() / "Android/Sdk/platform-tools/adb"
    adb = shutil.which("adb") or (str(fallback) if fallback.exists() else None)
    if not adb:
        parser.error("adb not found")
    base = [adb] + (["-s", args.serial] if args.serial else [])

    def run(*parts):
        return subprocess.check_output(base + list(parts), text=True, timeout=20).strip()

    def service_running():
        return run("shell", "if grep -q ' @nx809j_lab$' /proc/net/unix; then echo running; else echo stopped; fi") == "running"

    if not service_running():
        # Some vendor ROMs block background service starts. This activity has no window.
        result = run("shell", "am", "start", "-W", "-n", "dev.nx809j.lab/.StartServiceActivity")
        if "Error" in result or "Exception" in result:
            raise RuntimeError("Could not start the headless service")
        for _ in range(30):
            if service_running():
                time.sleep(0.2)
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("NX809J Lab service did not start")

    token = run("shell", "run-as", "dev.nx809j.lab", "cat", "files/control.token")
    if len(token) != 64 or any(c not in "0123456789abcdef" for c in token):
        raise RuntimeError("NX809J Lab service is not running; start the service via ADB")
    parts = [token, args.command]
    if args.command == "sample":
        parts += [args.sensor, str(args.seconds)]
    elif args.command != "status":
        parts += [args.group, args.sensor, args.field]
    port = int(run("forward", "tcp:0", "localabstract:nx809j_lab"))
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=40) as conn:
            conn.sendall((" ".join(parts) + "\n").encode("ascii"))
            with conn.makefile("rb") as stream:
                response = json.loads(stream.readline(8192))
        print(json.dumps(response, ensure_ascii=False, indent=2))
        return 0 if response.get("ok") else 1
    finally:
        subprocess.run(base + ["forward", "--remove", f"tcp:{port}"], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
