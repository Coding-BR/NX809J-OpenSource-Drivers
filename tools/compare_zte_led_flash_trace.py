#!/usr/bin/env python3
"""Compare simulated I2C traffic with the previous candidate, without a device."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FILES = ("zte_led.c", "tests/host_stubs.h", "tests/host_test.c")
SIZES = (1, 127, 128, 129, 260, 1024)

HARNESS = r'''#define main original_main
#include "host_test.c"
#undef main
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 260;
    u8 *data = calloc(1, 40 + n);
    struct firmware fw = { 40 + n, data };
    struct i2c_adapter adapter = { .functional = 1 };
    struct i2c_client client = { .adapter = &adapter };
    struct aw22xxx aw;
    if (!data) return 1;
    host_reset(); init_aw(&aw, &client);
    data[34] = 0xab; data[35] = 0xcd; data[38] = n >> 8; data[39] = n;
    for (int i = 0; i < n; i++) data[40+i] = i;
    set_test_fw_checksum(data, 40+n);
    host.boot_status_override = 1; host.checksum_after_erase = 0xabcd;
    allow_firmware_flash = true;
    aw22xxx_fw_loaded(&fw, &aw);
    fprintf(stderr, "state=%u\n", aw.container_update_state);
    free(data); return 0;
}
'''

OLD_RECV = '''	if (count > 0)
		((u8 *)buffer)[0] = host.boot_status_override && host.last_reg == 36
			? 5 : host.registers[host.last_reg & 0xff];'''
NEW_RECV = '''	if (count > 0) {
		if (host.boot_status_override && host.last_reg == 36)
			((u8 *)buffer)[0] = 5;
		else if (host.checksum_after_erase && host.flash_erase_commands &&
			 (host.last_reg == 37 || host.last_reg == 38))
			((u8 *)buffer)[0] = host.last_reg == 37
				? host.checksum_after_erase & 0xff : host.checksum_after_erase >> 8;
		else
			((u8 *)buffer)[0] = host.registers[host.last_reg & 0xff];
	}'''


def prepare(folder, revision):
    (folder / "tests").mkdir(parents=True)
    for name in FILES:
        relative = "drivers/zte_led/" + name
        source = (subprocess.check_output(["git", "show", f"{revision}:{relative}"],
                                          cwd=ROOT, text=True)
                  if revision else (ROOT / relative).read_text())
        if name == "tests/host_test.c":
            if revision:
                if OLD_RECV not in source or "int boot_status_override;" not in source:
                    raise ValueError("Unexpected reference harness")
                source = source.replace("int boot_status_override;",
                                        "int boot_status_override;\n\tint checksum_after_erase;")
                source = source.replace(OLD_RECV, NEW_RECV)
            needle = "const u8 *bytes = buffer;"
            if needle not in source:
                raise ValueError("Missing I2C instrumentation point")
            source = source.replace(needle, needle + '''
    printf("TX %d", count);
    for (int i = 0; i < count; i++) printf(" %02x", bytes[i]);
    printf("\\n");''', 1)
        (folder / name).write_text(source)
    (folder / "tests/trace.c").write_text(HARNESS)
    subprocess.run(["gcc", "-std=gnu11", "-O0", str(folder / "tests/trace.c"),
                    "-o", str(folder / "trace")], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", default="aede717")
    args = parser.parse_args()
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        folders = [Path(tmp) / "reference", Path(tmp) / "candidate"]
        for folder, revision in zip(folders, (args.reference, None)):
            prepare(folder, revision)
        for size in SIZES:
            runs = [subprocess.run([str(folder / "trace"), str(size)],
                                   check=True, capture_output=True) for folder in folders]
            if runs[0].stdout != runs[1].stdout or any(r.stderr.strip() != b"state=2" for r in runs):
                raise SystemExit(f"Trace or completion mismatch for {size} bytes")
            results.append({"payload_bytes": size, "identical": True,
                            "trace_sha256": hashlib.sha256(runs[0].stdout).hexdigest()})
    print(json.dumps({"reference": args.reference, "cases": results}, indent=2))


if __name__ == "__main__":
    main()
