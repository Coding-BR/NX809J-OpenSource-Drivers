#!/usr/bin/env python3
"""Exercise extracted qce50 decision functions with host-side state only."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/qce50_dlkm"
source = (DRIVER / "qce50.c").read_text()

def block(text, pattern):
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise ValueError(pattern)
    start = match.start()
    opening = text.index("{", match.end())
    depth = 0
    for pos in range(opening, len(text)):
        if text[pos] == "{":
            depth += 1
        elif text[pos] == "}":
            depth -= 1
            if depth == 0:
                end = pos + 1
                if text[end:end+1] == ";":
                    end += 1
                return text[start:end]
    raise ValueError("Unterminated block")

def macro(text, name):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"#define\s+" + re.escape(name) + r"\b", line):
            result = [line]
            while result[-1].endswith("\\"):
                i += 1
                result.append(lines[i])
            return "\n".join(result)
    raise ValueError(name)

header = (DRIVER / "qce.h").read_text()
registers = (DRIVER / "qcryptohw_50.h").read_text()
pieces = ["#include <stdbool.h>\n#include <errno.h>\n#include <assert.h>\n#include <stdio.h>",
          block(header, r"^struct ce_hw_support\s*(?=\{)"),
          """struct qce_device {
  bool support_core_irq, support_hw_key, support_clk_mgmt_sus_res;
  bool request_bw_before_clk, use_sw_aes_cbc_ecb_ctr_algo, use_sw_aead_algo;
  bool use_sw_aes_xts_algo, use_sw_ahash_algo, use_sw_hmac_algo;
  bool use_sw_aes_ccm_algo, no_get_around;
  unsigned int engines_avail, is_shared;
  struct { unsigned int major_version, minor_version, ce_device, ce_hw_instance; } ce_bam_info;
  struct { unsigned int no_of_timeouts, no_of_dummy_reqs; } qce_stats;
};"""]
for name in ("CRYPTO_ENCR_SNOW3G_SEL", "CRYPTO_ENCR_KASUMI_SEL",
             "CRYPTO_AUTH_SNOW3G_SEL", "CRYPTO_AUTH_KASUMI_SEL"):
    pieces.append(macro(registers, name))
for name in ("MAX_QCE_BAM_REQ", "OTA_SUPPORT_MASK"):
    pieces.append(macro(source, name))
for pattern in (r"^bool qce_supports_core_irqs\([^\n]*\)\s*",
                r"^void qce_clear_driver_stats\([^\n]*\)\s*",
                r"^int qce_hw_support\([^\n]*\)\s*"):
    pieces.append(block(source, pattern))
pieces.append(r"""
int main(void) {
 struct qce_device d = {0};
 struct ce_hw_support s = {0};
 assert(qce_hw_support(&d, NULL) == -EINVAL);
 assert(qce_hw_support(&d, &s) == 0);
 assert(s.sha_hmac && s.cmac && s.aes_xts && s.aes_ccm && s.bam);
 assert(!s.sha1_hmac_20 && !s.sha1_hmac && !s.sha256_hmac && !s.aes_key_192);
 assert(!s.ota && s.aligned_only && s.max_request == 1);
 d.engines_avail = OTA_SUPPORT_MASK;
 d.is_shared = 1; d.support_hw_key = true; d.no_get_around = true;
 d.support_clk_mgmt_sus_res = true; d.request_bw_before_clk = true;
 d.ce_bam_info.major_version = 5; d.ce_bam_info.minor_version = 1;
 d.ce_bam_info.ce_device = 7; d.ce_bam_info.ce_hw_instance = 3;
 d.use_sw_aes_cbc_ecb_ctr_algo = d.use_sw_aead_algo = true;
 d.use_sw_aes_xts_algo = d.use_sw_ahash_algo = true;
 d.use_sw_hmac_algo = d.use_sw_aes_ccm_algo = true;
 assert(qce_hw_support(&d, &s) == 0);
 assert(s.ota && s.is_shared && s.hw_key && !s.aligned_only && s.max_request == MAX_QCE_BAM_REQ);
 assert(s.clk_mgmt_sus_res && s.req_bw_before_clk && s.ce_device == 7 && s.ce_hw_instance == 3);
 assert(s.use_sw_aes_cbc_ecb_ctr_algo && s.use_sw_aead_algo && s.use_sw_aes_xts_algo);
 assert(s.use_sw_ahash_algo && s.use_sw_hmac_algo && s.use_sw_aes_ccm_algo);
 d.ce_bam_info.major_version = 6; d.ce_bam_info.minor_version = 0;
 d.engines_avail = OTA_SUPPORT_MASK & (OTA_SUPPORT_MASK - 1);
 assert(qce_hw_support(&d, &s) == 0 && !s.aligned_only && !s.ota);
 d.ce_bam_info.major_version = 4; d.ce_bam_info.minor_version = 9;
 assert(qce_hw_support(&d, &s) == 0 && s.aligned_only);
 assert(!qce_supports_core_irqs(&d));
 d.support_core_irq = true; assert(qce_supports_core_irqs(&d));
 d.qce_stats.no_of_timeouts = 8; d.qce_stats.no_of_dummy_reqs = 9;
 qce_clear_driver_stats(&d);
 assert(!d.qce_stats.no_of_timeouts && !d.qce_stats.no_of_dummy_reqs);
 puts("PASS: 15 simulated QCE capability checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "test.c").write_text("\n".join(pieces))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(path / "test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
