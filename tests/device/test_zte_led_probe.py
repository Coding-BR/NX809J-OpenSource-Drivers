#!/usr/bin/env python3
"""Exercise the LED probe against temporary files only."""
import os
import json
from pathlib import Path
import signal
import struct
import subprocess
import tempfile
import time

SOURCE = Path(__file__).with_name("zte_led_probe.c")
BUILD_ID = json.loads((SOURCE.parents[2] / "validation/zte-led-image-preflight.json").read_text())["candidate"]["build_id"]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        binary = root / "probe"
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-DPROBE_TEST_ROOT", f'-DEXPECTED_BUILD_ID="{BUILD_ID}"',
                        str(SOURCE), "-o", str(binary)], check=True)
        led = root / "sys/class/leds/aw22xxx_led"
        led.mkdir(parents=True)
        (led / "brightness").write_text("128\n")
        (led / "max_brightness").write_text("255\n")
        (led / "trigger").write_text("[none] timer\n")
        note = root / "sys/module/zte_led/notes/.note.gnu.build-id"
        note.parent.mkdir(parents=True)
        def set_id(value):
            desc = bytes.fromhex(value)
            note.write_bytes(struct.pack("<III", 4, len(desc), 3) + b"GNU\0" + desc)
        set_id(BUILD_ID)
        driver = root / "sys/bus/i2c/devices/5-006a/driver"
        driver.parent.mkdir(parents=True)
        driver.symlink_to("../../drivers/aw22xxx_led")
        env = {**os.environ, "PROBE_TEST_ROOT": str(root)}
        def run(*args):
            return subprocess.run([binary, *args], env=env, capture_output=True, timeout=5)
        assert run("--check").returncode == 0 and (led / "brightness").read_text() == "128\n"
        assert run("--apply", "8").returncode == 0 and (led / "brightness").read_text() == "128\n"
        assert run("--apply", "17").returncode != 0
        set_id("00" * 20)
        assert run("--apply", "8").returncode != 0 and (led / "brightness").read_text() == "128\n"
        set_id(BUILD_ID)
        (led / "trigger").write_text("none [timer]\n")
        assert run("--apply", "8").returncode != 0 and (led / "brightness").read_text() == "128\n"
        (led / "trigger").write_text("[none] timer\n")
        process = subprocess.Popen([binary, "--apply", "8"], env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        deadline = time.monotonic() + 3
        while (led / "brightness").read_text() != "8\n" and time.monotonic() < deadline:
            time.sleep(0.005)
        assert (led / "brightness").read_text() == "8\n"
        process.send_signal(signal.SIGTERM)
        process.communicate(timeout=5)
        assert process.returncode != 0 and (led / "brightness").read_text() == "128\n"
    print("PASS LED probe simulated checks and restoration")


if __name__ == "__main__":
    main()
