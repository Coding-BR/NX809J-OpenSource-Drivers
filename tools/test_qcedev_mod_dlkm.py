#!/usr/bin/env python3
"""Run extracted QCE device validation routines with host-only request data."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/qcedev-mod_dlkm"
source = (DRIVER / "qcedev.c").read_text()

def function(name):
    match = re.search(r"^static int " + name + r"\([^;]*?\)\s*\{", source, re.MULTILINE)
    if not match:
        raise ValueError(name)
    opening = source.index("{", match.start())
    depth = 0
    for pos in range(opening, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if not depth:
                return source[match.start():pos + 1]
    raise ValueError("Unterminated " + name)

support = (DRIVER / "qce.h").read_text()
match = re.search(r"struct ce_hw_support\s*\{.*?\};", support, re.DOTALL)
assert match
preamble = """
#include <stdbool.h>
#include <stdint.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include "linux/qcedev.h"
#define U32_MAX UINT32_MAX
#define pr_err(...) ((void)0)
"""
control = """
struct qcedev_control {
 struct ce_hw_support ce_support;
 struct { bool hw_key_support; } platform_support;
};
"""
tests = r"""
static unsigned int checks;
#define CHECK(x) do { if (!(x)) { fprintf(stderr, "failed line %d\n", __LINE__); return 1; } checks++; } while (0)
int main(void) {
 struct qcedev_control c = {0};
 struct qcedev_cipher_op_req key = {0};
 struct qcedev_sha_op_req sha = {0};
 CHECK(is_valid_alg_mode(QCEDEV_ALG_AES, QCEDEV_AES_MODE_CBC));
 CHECK(is_valid_alg_mode(QCEDEV_ALG_AES, QCEDEV_AES_MODE_ECB));
 CHECK(is_valid_alg_mode(QCEDEV_ALG_AES, QCEDEV_AES_MODE_CTR));
 CHECK(!is_valid_alg_mode(QCEDEV_ALG_AES, QCEDEV_AES_MODE_XTS));
 CHECK(!is_valid_alg_mode(QCEDEV_ALG_DES, QCEDEV_AES_MODE_CBC));
 key.encklen = QCEDEV_AES_KEY_128;
 CHECK(qcedev_check_key(&key, &c) == 0);
 key.encklen = QCEDEV_AES_KEY_192;
 CHECK(qcedev_check_key(&key, &c) == -EINVAL);
 c.ce_support.aes_key_192 = true;
 CHECK(qcedev_check_key(&key, &c) == 0);
 key.encklen = QCEDEV_AES_KEY_256 * 2; key.mode = QCEDEV_AES_MODE_XTS;
 CHECK(qcedev_check_key(&key, &c) == 0);
 key.encklen = 17;
 CHECK(qcedev_check_key(&key, &c) == -EINVAL);
 key.encklen = 0; key.enckey[0] = 1;
 CHECK(qcedev_check_key(&key, &c) == -EINVAL);
 key.enckey[0] = 0; key.op = QCEDEV_OPER_ENC;
 CHECK(qcedev_check_key(&key, &c) == -EINVAL);
 c.platform_support.hw_key_support = true;
 CHECK(qcedev_check_key(&key, &c) == 0);
 CHECK(qcedev_check_sha_params(&sha, &c) == -EINVAL);
 sha.entries = 1; sha.data_len = 4; sha.data[0].len = 4; sha.alg = QCEDEV_ALG_SHA256;
 CHECK(qcedev_check_sha_params(&sha, &c) == 0);
 sha.data_len = 5;
 CHECK(qcedev_check_sha_params(&sha, &c) == -EINVAL);
 sha.data_len = 4; sha.alg = QCEDEV_ALG_SHA256_HMAC;
 CHECK(qcedev_check_sha_params(&sha, &c) == -EINVAL);
 sha.authkey = (unsigned char *)&key; sha.authklen = 16;
 CHECK(qcedev_check_sha_params(&sha, &c) == 0);
 sha.alg = QCEDEV_ALG_AES_CMAC;
 CHECK(qcedev_check_sha_params(&sha, &c) == -EINVAL);
 c.ce_support.cmac = true;
 CHECK(qcedev_check_sha_params(&sha, &c) == 0);
 sha.authklen = 17;
 CHECK(qcedev_check_sha_params(&sha, &c) == -EINVAL);
 sha.alg = QCEDEV_ALG_SHA1; sha.entries = 2;
 sha.data[0].len = UINT32_MAX; sha.data[1].len = 1;
 CHECK(qcedev_check_sha_params(&sha, &c) == -EINVAL);
 printf("PASS: %u simulated QCE device validation checks\n", checks);
 return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    code = "\n".join([preamble, match.group(), control, function("qcedev_check_key"),
                       function("qcedev_check_sha_params"), function("is_valid_alg_mode"), tests])
    (path / "test.c").write_text(code)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-I", str(DRIVER / "include"),
                    str(path / "test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
