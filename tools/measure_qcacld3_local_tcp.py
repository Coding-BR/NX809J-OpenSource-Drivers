#!/usr/bin/env python3
"""Measure a bounded, synthetic TCP transfer over the phone's Wi-Fi LAN."""
import argparse
import datetime
import ipaddress
import json
import re
import socket
import subprocess
import threading
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--mib", type=int, default=64, choices=range(1, 513), metavar="1..512")
    args = parser.parse_args()

    def phone(command, timeout=15):
        return subprocess.run([args.adb, "shell", command], capture_output=True,
                              text=True, timeout=timeout, check=True).stdout.strip()

    match = re.search(r"inet (\d+\.\d+\.\d+\.\d+/\d+)",
                      phone("ip -o -4 addr show wlan0"))
    if not match:
        raise SystemExit("Wi-Fi IPv4 unavailable")
    phone_ip = ipaddress.ip_interface(match.group(1))
    interfaces = json.loads(subprocess.check_output(["ip", "-j", "-4", "addr", "show"]))
    host_ip = next((a["local"] for i in interfaces
                    if i["ifname"].startswith(("en", "eth"))
                    for a in i.get("addr_info", [])
                    if ipaddress.ip_address(a["local"]) in phone_ip.network), None)
    if not host_ip or "dev wlan0" not in phone("ip route get " + host_ip):
        raise SystemExit("No wired LAN endpoint routed through wlan0")

    size = args.mib * 1024 * 1024
    results = {}
    for direction in ("download", "upload"):
        with socket.socket() as listener:
            listener.settimeout(30)
            listener.bind((host_ip, 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            result = {}

            def serve():
                try:
                    conn, peer = listener.accept()
                    with conn:
                        if peer[0] != str(phone_ip.ip):
                            raise ValueError("Unexpected peer")
                        conn.settimeout(90)
                        count = 0
                        start = time.monotonic()
                        if direction == "download":
                            block = bytes(262144)
                            while count < size:
                                chunk = block[:min(len(block), size - count)]
                                conn.sendall(chunk)
                                count += len(chunk)
                            conn.shutdown(socket.SHUT_WR)
                        else:
                            while count < size:
                                block = conn.recv(min(262144, size - count))
                                if not block:
                                    break
                                count += len(block)
                        result.update(bytes=count, seconds=time.monotonic() - start)
                except Exception as exc:
                    result["error"] = type(exc).__name__

            worker = threading.Thread(target=serve, daemon=True)
            worker.start()
            if direction == "download":
                command = f"nc -w 5 -W 90 {host_ip} {port} </dev/null | wc -c"
            else:
                command = (f"dd if=/dev/zero bs=65536 count={args.mib * 16} 2>/dev/null | "
                           f"nc -q 1 -w 5 -W 90 {host_ip} {port} >/dev/null")
            start = time.monotonic()
            output = phone(command, timeout=105)
            elapsed = time.monotonic() - start
            worker.join(2)
            if worker.is_alive() or result.get("bytes") != size:
                raise SystemExit("Incomplete transfer")
            if direction == "download" and output != str(size):
                raise SystemExit("Phone byte count mismatch")
            results[direction] = {
                "bytes": size,
                "server_seconds": round(result["seconds"], 3),
                "approx_server_mbps": round(size * 8 / result["seconds"] / 1e6, 1),
                "end_to_end_seconds": round(elapsed, 3),
            }

    print(json.dumps({
        "observed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "method": "Synthetic TCP over local LAN, wlan0 to wired host, one stream per direction",
        "caveat": "Short test. Server send timing includes socket buffering and is not a calibrated throughput benchmark.",
        "results": results,
    }, indent=2))


if __name__ == "__main__":
    main()
