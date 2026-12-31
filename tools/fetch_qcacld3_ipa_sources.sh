#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Fetch the pinned public IPA sources and the diagnostic RMNET header.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
dest=${1:?Pass a new destination directory}
[[ ! -e "$dest" ]] || { echo "Destination already exists" >&2; exit 1; }
mkdir -p "$dest"
rev=c36883418ca9ecd2c1e6e4a917ee319e3adaa6be
device=3ea05dd4de1901cb50ddfcf2a8a248eda915ee38
git -C "$dest" init -q
git -C "$dest" remote add origin https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850.git
git -C "$dest" sparse-checkout init --cone
git -C "$dest" sparse-checkout set vendor/qcom/opensource/dataipa
git -C "$dest" fetch --depth=1 --filter=blob:none origin "$rev"
git -C "$dest" checkout --detach FETCH_HEAD
file=vendor/qcom/opensource/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa.c
curl -fsSL "https://raw.githubusercontent.com/hsyscq/hongmo11/$device/$file" -o "$dest/$file"
mkdir -p "$dest/.nx-overlay/uapi/linux"
curl -fsSL 'https://android.googlesource.com/kernel/msm/+/75d28b6082384d9a589cb72b44953381c734f508/include/uapi/linux/msm_rmnet.h?format=TEXT' |
    base64 -d > "$dest/.nx-overlay/uapi/linux/msm_rmnet.h"
echo '6620ab4108e39f384a521f04345db43d983c213356ba9dfb538c99670bf68311  '"$dest/.nx-overlay/uapi/linux/msm_rmnet.h" | sha256sum -c -
"${TEST_PYTHON:-python3}" "$root/tools/verify_qcacld3_ipa_sources.py" "$dest/vendor/qcom/opensource/dataipa" \
    "$root/references/oneplus-sm8850-dataipa-c368/manifest.json"
mkdir -p "$dest/.nx-overlay-full/uapi/linux"
curl -fsSL 'https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/uapi/linux/msm_rmnet.h' \
    -o "$dest/.nx-overlay-full/uapi/linux/msm_rmnet.h"
echo '51f90b0a374c278843ef371cac935aedc217d6f706be4bcb031eaf2dc50e3829  '"$dest/.nx-overlay-full/uapi/linux/msm_rmnet.h" | sha256sum -c -
