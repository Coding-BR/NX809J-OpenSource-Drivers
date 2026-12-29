#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Add split BTF against an exact, independently captured device kernel BTF.
set -euo pipefail
if [[ $# != 5 ]]; then
    echo "Usage: $0 UNSIGNED_KO DEVICE_VMLINUX_BTF EXPECTED_SHA256 RESOLVE_BTFIDS NEW_KO" >&2
    exit 2
fi
module=$(realpath "$1")
base=$(realpath "$2")
resolver=$(realpath "$4")
output=$5
[[ ! -e "$output" ]] || { echo "Output exists" >&2; exit 1; }
echo "$3  $base" | sha256sum --check --status
if [[ -n $(modinfo -F sig_id "$module") ]]; then
    echo "Input must be unsigned" >&2
    exit 1
fi
if readelf -SW "$module" | grep -E '\.BTF(\.base)?[[:space:]]' >/dev/null; then
    echo "Input already contains BTF" >&2
    exit 1
fi
tmp=$(mktemp "${output}.XXXXXX")
trap 'rm -f "$tmp"' EXIT
cp "$module" "$tmp"
# Use the exact device base. Avoid distilled_base because duplicate type
# names and sizes in this base make its relocation ambiguous in libbpf.
pahole -J -j \
    --btf_features=encode_force,var,float,enum64,decl_tag,type_tag,optimized_func,consistent_func,decl_tag_kfuncs \
    --lang_exclude=rust --btf_base "$base" "$tmp"
"$resolver" -b "$base" "$tmp"
if readelf -SW "$tmp" | grep -E '\.BTF\.base[[:space:]]' >/dev/null; then
    echo "Unexpected distilled base" >&2
    exit 1
fi
readelf -SW "$tmp" | grep -E '\.BTF[[:space:]]' >/dev/null
bpftool -B "$base" btf dump file "$tmp" format raw > /dev/null
mv -n "$tmp" "$output"
[[ ! -e "$tmp" ]] || { echo "Output was not created" >&2; exit 1; }
trap - EXIT
echo "Validated split BTF in $output"
