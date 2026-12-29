#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Fetch a pinned public source into a new, dedicated working directory.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
DEST=${1:?Pass a new destination directory}
[ ! -e "$DEST" ] || { echo "Destination already exists: $DEST" >&2; exit 1; }
REV=c36883418ca9ecd2c1e6e4a917ee319e3adaa6be
PATCH="$ROOT/references/oneplus-sm8850-qcacld3-137c/compatibility.patch"
mkdir -p "$DEST"
git -C "$DEST" init -q
git -C "$DEST" remote add origin https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850.git
git -C "$DEST" sparse-checkout init --cone
git -C "$DEST" sparse-checkout set vendor/qcom/opensource/wlan/qcacld-3.0 \
    vendor/qcom/opensource/wlan/qca-wifi-host-cmn vendor/qcom/opensource/wlan/fw-api \
    vendor/qcom/opensource/wlan/platform/inc vendor/qcom/opensource/dataipa/drivers/platform/msm/include
git -C "$DEST" fetch --depth=1 --filter=blob:none origin "$REV"
git -C "$DEST" checkout --detach FETCH_HEAD
git -C "$DEST" apply --check "$PATCH"
git -C "$DEST" apply "$PATCH"
