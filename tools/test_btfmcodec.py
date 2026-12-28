#!/usr/bin/env python3
"""Test the original Bluetooth/FM codec state names with host stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/btfmcodec"
source = (driver / "btfm_codec.c").read_text()
header = (driver / "include/btfm_codec.h").read_text()
state = re.search(r"enum btfmcodec_states\s*\{[^}]*\}", header, re.S).group()
function = re.search(r"char \*coverttostring\(enum btfmcodec_states state\)\s*\{.*?\n\}", source, re.S).group()
tests = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    assert(!strcmp(coverttostring(IDLE), "IDLE"));
    assert(!strcmp(coverttostring(BT_Connected), "BT_CONNECTED"));
    assert(!strcmp(coverttostring(BT_Connecting), "BT_CONNECTING"));
    assert(!strcmp(coverttostring(BTADV_AUDIO_Connected), "BTADV_AUDIO_CONNECTED"));
    assert(!strcmp(coverttostring(BTADV_AUDIO_Connecting), "BTADV_AUDIO_CONNECTING"));
    assert(!strcmp(coverttostring((enum btfmcodec_states)99), "INVALID_STATE"));
    puts("PASS: 6 simulated Bluetooth codec state checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(state + ";\n" + function + "\n" + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
