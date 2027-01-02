#!/usr/bin/env bash
# Offline device build only. No phone access or partition writes.
set -euo pipefail
project=/work/project
mkdir -p /work/cache /work/logs
exec > >(tee -a /work/logs/kernel-build.log) 2>&1
trap 'status=$?; echo "$status" > /work/logs/kernel-build.status' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
git config --global --add safe.directory "$project"
git config --global --add safe.directory "$project/linux"
test "$(git -C "$project" rev-parse HEAD)" = 0be2ddfc1aea12bba585905bdf27cabe07d1cf54
test "$(git -C "$project/linux" rev-parse HEAD)" = c41a718f829c3ed2fcb4f705010d0b721352419a
if [ -e "$project/out" ]; then
  [ "${RESUME:-0}" = 1 ] && [ -f "$project/out/kernel/.config" ] ||
    { echo "Output already exists; set RESUME=1 to resume a configured build." >&2; exit 1; }
fi
python3 - <<'PY'
import hashlib, io, pathlib, tarfile, urllib.request
url = "https://dl-cdn.alpinelinux.org/alpine/v3.25/main/aarch64/busybox-static-1.38.0-r13.apk"
expected = "7b67f19e3bda637873475a1e7073c6f5e380ec34e12065865c58b9e308afdbcb"
data = urllib.request.urlopen(url, timeout=90).read()
assert hashlib.sha256(data).hexdigest() == expected, "BusyBox package checksum mismatch"
with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
    binary = archive.extractfile("bin/busybox.static")
    assert binary is not None
    path = pathlib.Path("/work/cache/busybox.static")
    path.write_bytes(binary.read())
    path.chmod(0o755)
PY
file /work/cache/busybox.static
cd "$project"
export BUSYBOX=/work/cache/busybox.static
scripts/build.sh all
echo "Kernel, DTB and modules built."
