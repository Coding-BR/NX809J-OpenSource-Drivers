#!/usr/bin/env python3
"""Sign a local kernel module with a supplied project certificate. No device access."""
import argparse
import subprocess
import tempfile
from pathlib import Path

MAGIC = b"~Module signature appended~\n"


def split_signature(data):
    if not data.endswith(MAGIC):
        return data, None
    data = data[:-len(MAGIC)]
    if len(data) < 12:
        raise ValueError("Truncated module signature")
    size = int.from_bytes(data[-4:], "big")
    if not 0 < size < len(data) - 12:
        raise ValueError("Invalid module signature size")
    return data[:-12-size], data[-12-size:-12]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("input", "output", "key", "cert", "sign-file"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    payload, _ = split_signature(args.input.read_bytes())
    if not payload.startswith(b"\x7fELF"):
        parser.error("input must be an ELF kernel module")
    with args.output.open("xb") as dest:
        dest.write(payload)
    try:
        subprocess.run([str(args.sign_file.resolve()), "sha256", str(args.key),
                        str(args.cert), str(args.output)], check=True)
        signed_payload, signature = split_signature(args.output.read_bytes())
        if signed_payload != payload or not signature:
            raise ValueError("Signed module payload changed or signature missing")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "payload").write_bytes(payload)
            (path / "signature.der").write_bytes(signature)
            subprocess.run(["openssl", "cms", "-verify", "-binary", "-inform", "DER",
                            "-in", str(path / "signature.der"), "-content", str(path / "payload"),
                            "-certfile", str(args.cert), "-nointern", "-CAfile", str(args.cert),
                            "-purpose", "any", "-out", "/dev/null"], check=True)
    except Exception:
        args.output.unlink(missing_ok=True)
        raise
    print(args.output)


if __name__ == "__main__":
    main()
