#!/usr/bin/env python3
"""Adapt the pinned SM8750 QMI source to the NX809J descriptor layout."""
import argparse
from pathlib import Path
import re
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Pinned cnss_utils source directory")
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    files = (
        "wlan_firmware_service_v01.c", "wlan_firmware_service_v01.h",
        "device_management_service_v01.c", "device_management_service_v01.h",
        "ip_multimedia_subsystem_private_service_v01.c",
        "ip_multimedia_subsystem_private_service_v01.h",
    )
    for name in files:
        shutil.copyfile(args.source / name, args.output / name)
    c = args.output / files[0]
    h = args.output / files[1]
    source = c.read_text() + '\nMODULE_AUTHOR("Coding-BR");\nMODULE_VERSION("coding-br-wlan-firmware-review");\n'
    header = h.read_text()
    # Trailing TLVs absent in the original NX809J descriptor arrays.
    changes = {
        "bdf_download_resp": ("xo_trim_val_valid", {0x11}),
        "cap_resp": ("ddr_file_download_support_valid", {0x2b, 0x2c}),
        "phy_cap_resp": ("aux_support_valid", {0x15, 0x16}),
        "wlan_cfg_req": ("ext_tgt_cfg_valid", {0x1a, 0x1b}),
    }
    for name, (cut, tlvs) in changes.items():
        pattern = r"(struct qmi_elem_info wlfw_" + name + r"_msg_v01_ei\[\] = \{)(.*?)(\n\};)"
        def replace_array(match):
            def replace_block(block):
                value = re.search(r"\.tlv_type\s*=\s*(0x[0-9a-fA-F]+)", block[0])
                return "" if value and int(value[1], 16) in tlvs else block[0]
            body = re.sub(r"\n\t\{.*?\n\t\},", replace_block, match[2], flags=re.S)
            return match[1] + body + match[3]
        source, count = re.subn(pattern, replace_array, source, flags=re.S)
        if count != 1:
            raise ValueError(name)
        pattern = r"(struct wlfw_" + name + r"_msg_v01 \{)(.*?)(\n\};)"
        def replace_struct(match):
            return match[1] + match[2][:match[2].index("\n\tu8 " + cut + ";")] + match[3]
        header, count = re.subn(pattern, replace_struct, header, flags=re.S)
        if count != 1:
            raise ValueError(name)
    extras = (
        "wlfw_ddr_file_mem_info_s_v01_ei", "wlfw_ddr_file_download_req_msg_v01_ei",
        "wlfw_ddr_file_download_resp_msg_v01_ei",
        "wlfw_partner_chip_state_info_req_msg_v01_ei",
        "wlfw_partner_chip_state_info_resp_msg_v01_ei",
    )
    for name in extras:
        pattern = (r"(?m)^(?:static )?struct qmi_elem_info " + name +
                   r"\[\] = \{.*?\n\};(?:\nEXPORT_SYMBOL\(" + name + r"\);)?\n")
        source, count = re.subn(pattern, "", source, flags=re.S)
        if count != 1:
            raise ValueError(name)
        header = re.sub(r"(?m)^extern struct qmi_elem_info " + name + r"\[\];\n", "", header)
    c.write_text(source)
    h.write_text(header)


if __name__ == "__main__":
    main()
