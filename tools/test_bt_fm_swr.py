#!/usr/bin/env python3
"""Exercise original Bluetooth/FM codec selection with host-side stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/bt_fm_swr"
main = (driver / "btfm_swr.c").read_text()
interface = (driver / "btfm_swr_hw_interface.c").read_text()
slave = (driver / "btfm_swr_slave.h").read_text()
header = (driver / "btfm_swr_hw_interface.h").read_text()

def extract(source, name):
    match = re.search(r"^(?:int|void) " + name + r"\([^;{}]*\)\s*\{", source, re.M)
    if not match:
        raise ValueError(name)
    depth = 0
    for pos in range(match.end() - 1, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if depth == 0:
            return source[match.start():pos + 1]
    raise ValueError(name)

enums = "\n".join(re.findall(r"enum\s*\{[^}]*\};", slave))
codec = re.search(r"enum Codec\s*\{[^}]*\};", header).group()
preamble = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define BTFMSWR_ERR(...) ((void)0)
#define BTFMSWR_INFO(...) ((void)0)
"""
preamble += enums + "\n" + codec + r"""
enum { EVROS = 0, GANGES = 1 };
static uint8_t usecase_codec;
static const char *codec_text[15];
"""
tests = r"""
static int checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
int main(void) {
    uint32_t rate;
    CHECK(btfm_get_bt_soc_index(QCA_GANGES_SOC_ID_0100) == GANGES);
    CHECK(btfm_get_bt_soc_index(QCA_ORNE_SOC_ID_0100) == GANGES);
    CHECK(btfm_get_bt_soc_index(QCA_COLOGNE_SOC_ID_0100) == GANGES);
    CHECK(btfm_get_bt_soc_index(QCA_EVROS_SOC_ID_0105) == EVROS);
    CHECK(btfm_get_bt_soc_index(0) == GANGES);
    usecase_codec = SBC; rate = 44100; btfm_get_sampling_rate(&rate); CHECK(rate == 44100);
    usecase_codec = LDAC; rate = 48000; btfm_get_sampling_rate(&rate); CHECK(rate == 96000);
    usecase_codec = APTX_AD; rate = 44100; btfm_get_sampling_rate(&rate); CHECK(rate == 88200);
    usecase_codec = LHDC; rate = 32000; btfm_get_sampling_rate(&rate); CHECK(rate == 32000);
    usecase_codec = LC3; rate = 48000; btfm_get_sampling_rate(&rate); CHECK(rate == 96000);
    usecase_codec = APTX_AD_QLEA; rate = 48000; btfm_get_sampling_rate(&rate); CHECK(rate == 192000);
    usecase_codec = 255; rate = 48000; btfm_get_sampling_rate(&rate); CHECK(rate == 48000);
    printf("PASS: %d simulated Bluetooth SoundWire codec checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    code = preamble
    code += extract(main, "btfm_get_bt_soc_index") + "\n" + extract(interface, "btfm_get_sampling_rate") + tests
    (path / "test.c").write_text(code)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-Wno-unused-variable", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
