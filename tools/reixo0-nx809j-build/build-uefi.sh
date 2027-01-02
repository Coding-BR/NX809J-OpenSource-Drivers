#!/usr/bin/env bash
# Build offline only. Inputs and output may contain proprietary firmware.
set -euo pipefail
project=/work/project
mu=$project/tools/dl/Mu-Silicium
test "$(git -c safe.directory="$project/uefi/mu-silicium-nx809j" -C "$project/uefi/mu-silicium-nx809j" rev-parse HEAD)" = 637903a6f6fe7945de43e8c79c7c8370901467ac
test "$(git -c safe.directory="$mu" -C "$mu" rev-parse HEAD)" = 64867477767c944dc39b3869a013a4ea89ccaf75
test -s /work/private-inputs/uefi_a.img
test ! -e "$project/uefi/mu-silicium-nx809j/out/Mu-nx809j.img"
mkdir -p /work/logs
exec > >(tee /work/logs/uefi-build.log) 2>&1
trap 'status=$?; echo "$status" > /work/logs/uefi-build.status' EXIT
python3 -m venv /work/uefi-venv
/work/uefi-venv/bin/pip install -r "$mu/pip-requirements.txt"
# The pinned port requests a Git submodule path absent from Mu-Silicium's
# .gitmodules and tree. Remove only that stale setup request in the local copy.
device_build=$project/uefi/mu-silicium-nx809j/nx809jPkg/DeviceBuild.py
if [ ! -e "$mu/Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl" ]; then
  test -z "$(git -C "$mu" ls-files -- Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl)"
  python3 - "$device_build" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
data = p.read_bytes()
lines = data.splitlines(keepends=True)
needle = b'RequiredSubmodule ("Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl", True)'
matches = [line for line in lines if needle in line]
if len(matches) == 1:
    p.write_bytes(b"".join(line for line in lines if needle not in line))
elif len(matches) != 0:
    raise RuntimeError("Unexpected DeviceBuild.py content")
PY
  git -c safe.directory="$project/uefi/mu-silicium-nx809j" -C "$project/uefi/mu-silicium-nx809j" \
    diff -- nx809jPkg/DeviceBuild.py > /work/logs/uefi-compat.patch
fi
# Restore the pinned EDK2 external tools before invoking the build.
(cd "$mu" && /work/uefi-venv/bin/python3 Platforms/ZTE/nx809jPkg/DeviceBuild.py --update -t RELEASE)
# The NX809J port predates the pinned Mu-Silicium FDF refactor.
# Match the upstream Infiniti platform's Rules.fdf.inc include.
python3 - "$project/uefi/mu-silicium-nx809j/nx809jPkg/nx809j.fdf" <<'PYFDF'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
data = p.read_bytes()
old = b"!include SiliciumPkg/Common.fdf.inc"
new = b"!include SiliciumPkg/Rules.fdf.inc"
if data.count(old) == 1:
    p.write_bytes(data.replace(old, new))
elif data.count(new) != 1:
    raise RuntimeError("Unexpected NX809J FDF include")
PYFDF
git -c safe.directory="$project/uefi/mu-silicium-nx809j" -C "$project/uefi/mu-silicium-nx809j" \
  diff -- nx809jPkg/nx809j.fdf > /work/logs/uefi-fdf-compat.patch
# PrintDxe was removed from the current Mu-Silicium Infiniti driver lists.
# Remove the stale entries from the NX809J copies of those lists.
python3 - "$project/uefi/mu-silicium-nx809j/nx809jPkg/Include" <<'PYINC'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
entry = b"INF MdeModulePkg/Universal/PrintDxe/PrintDxe.inf"
for name in ("DXE.inc", "APRIORI.inc"):
    p = root / name
    data = p.read_bytes()
    lines = data.splitlines(keepends=True)
    matches = [line for line in lines if entry in line]
    if len(matches) == 1:
        p.write_bytes(b"".join(line for line in lines if entry not in line))
    elif len(matches) != 0:
        raise RuntimeError("Unexpected PrintDxe entries")
PYINC
git -c safe.directory="$project/uefi/mu-silicium-nx809j" -C "$project/uefi/mu-silicium-nx809j" \
  diff -- nx809jPkg/Include > /work/logs/uefi-include-compat.patch
# Restore the upstream historical binary UEFI rule removed during the FDF
# refactor. The NX809J port still references binary UEFI_DRIVER modules.
python3 - "$project/uefi/mu-silicium-nx809j/nx809jPkg/nx809j.fdf" <<'PYRULE'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
data = p.read_bytes()
marker = b"!include SiliciumPkg/Rules.fdf.inc"
rule = b"""
[Rule.Common.UEFI_DRIVER.BINARY]
  FILE DRIVER = $(NAMED_GUID) {
    DXE_DEPEX DXE_DEPEX Optional      |.depex
    PE32      PE32                    |.efi
    UI        STRING="$(MODULE_NAME)" Optional
    VERSION   STRING="$(INF_VERSION)" Optional BUILD_NUM=$(BUILD_NUMBER)
  }
"""
if b"[Rule.Common.UEFI_DRIVER.BINARY]" not in data:
    assert data.count(marker) == 1
    data = data.replace(marker, marker + b"\n" + rule)
    p.write_bytes(data)
PYRULE
git -c safe.directory="$project/uefi/mu-silicium-nx809j" -C "$project/uefi/mu-silicium-nx809j" \
  diff -- nx809jPkg/nx809j.fdf > /work/logs/uefi-fdf-compat.patch
export UEFI_IMG=/work/private-inputs/uefi_a.img
export DTB=$project/out/kernel/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb
export AVBTOOL=$project/tools/avb/avbtool.py MU=$mu PY=/work/uefi-venv/bin/python3
cd "$project"
sh uefi/build-mu.sh
sha256sum "$project/uefi/mu-silicium-nx809j/out/Mu-nx809j.img" > /work/logs/uefi-output.sha256
echo "UEFI candidate built offline."
