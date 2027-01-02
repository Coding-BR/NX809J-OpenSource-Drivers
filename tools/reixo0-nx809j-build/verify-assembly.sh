#!/usr/bin/env bash
set -euo pipefail
root=/work/fedora-build/root
base=/work/fedora-build
test -s "$base/userdata-UNVERIFIED.img"
release=$(basename "$(find "$root/usr/lib/modules" -mindepth 1 -maxdepth 1 -type d -print -quit)")
rpm --root "$root" --dbpath /usr/lib/sysimage/rpm -q linux-nx809j nx809j-device larks-nx809j larks-phone-nx809j larks-apps-nx809j
cmp "$root/usr/lib/modules/$release/Image" "$root/boot/nx809j/$release/linux"
cmp "$root/usr/lib/modules/$release/dtb/qcom/kaanapali-nubia-nx809j.dtb" "$root/boot/nx809j/$release/kaanapali-nubia-nx809j.dtb"
test -f "$root/boot/loader/entries/nx809j-$release.conf"
test -L "$root/etc/systemd/system/multi-user.target.wants/nx809j-larks.service"
python3 - "$root" <<'PY'
import pathlib, struct, sys
root = pathlib.Path(sys.argv[1])
efi = (root / "boot/EFI/BOOT/BOOTAA64.EFI").read_bytes()
offset = struct.unpack_from("<I", efi, 0x3c)[0]
assert efi[:2] == b"MZ" and efi[offset:offset+4] == b"PE\0\0"
assert struct.unpack_from("<H", efi, offset+4)[0] == 0xaa64
print("ARM64 EFI binary verified")
PY
python3 - "$root" <<'PYVERIFY'
import hmac, pathlib, subprocess, sys
root = pathlib.Path(sys.argv[1])
shadow = next(line.split(":")[1] for line in (root / "etc/shadow").read_text().splitlines() if line.startswith("alarm:"))
assert shadow.startswith("$6$")
salt = shadow.split("$")[2]
password = pathlib.Path("/work/private-inputs/fedora-initial-password.txt").read_bytes()
actual = subprocess.run(["openssl", "passwd", "-6", "-salt", salt, "-stdin"], input=password, capture_output=True, check=True).stdout.decode().strip()
assert hmac.compare_digest(actual, shadow), "Password verification failed"
print("Initial account password verified")
PYVERIFY
python3 /scripts/verify-sparse.py "$base/userdata-UNVERIFIED.img"
python3 /scripts/compare-sparse.py "$base/userdata-UNVERIFIED.img" "$base/userdata.raw"
sha256sum -c /work/logs/fedora-image.sha256
mkdir -p /work/logs
echo "Offline assembly verification passed."
