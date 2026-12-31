#!/usr/bin/env python3
"""Create a minimal newc initramfs without requiring root or mknod."""
import argparse
import gzip
from pathlib import Path
import stat


SUITES = {
    "zte_misc": ("zte_misc.ko", "zte_misc_lifecycle_test.ko"),
    "zlog_protected": ("zlog_test_support.ko", "zte_misc.ko", "zlog_common.ko",
                       "zlog_test.ko", "zlog_lifetime_test.ko", "zlog_node_collision.ko"),
    "zte_power_supply": ("zte_power_supply.ko", "zte_power_supply_test.ko"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--suite", choices=SUITES, default="zte_misc")
    args = parser.parse_args()
    archive = bytearray()
    inode = 0

    def add(name, mode, data=b"", major=0, minor=0):
        nonlocal inode
        inode += 1
        encoded = name.encode() + b"\0"
        fields = (inode, mode, 0, 0, 1, 0, len(data), 0, 0, major, minor,
                  len(encoded), 0)
        archive.extend(b"070701" + b"".join(f"{v:08x}".encode() for v in fields))
        archive.extend(encoded)
        archive.extend(b"\0" * (-len(archive) % 4))
        archive.extend(data)
        archive.extend(b"\0" * (-len(archive) % 4))

    for name in ("dev", "proc", "sys"):
        add(name, stat.S_IFDIR | 0o755)
    add("dev/console", stat.S_IFCHR | 0o600, major=5, minor=1)
    for name in ("init", *SUITES[args.suite]):
        add(name, stat.S_IFREG | (0o755 if name == "init" else 0o644),
            (args.directory / name).read_bytes())
    add("TRAILER!!!", 0)
    with args.output.open("xb") as output:
        with gzip.GzipFile(fileobj=output, mode="wb", mtime=0) as compressed:
            compressed.write(archive)


if __name__ == "__main__":
    main()
