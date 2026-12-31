import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InitramfsCompatibilityTests(unittest.TestCase):
    def test_historical_suites_generate_identical_archives(self):
        suites = {
            "zte_misc": ("zte_misc.ko", "zte_misc_lifecycle_test.ko"),
            "zte_power_supply": ("zte_power_supply.ko", "zte_power_supply_test.ko"),
        }
        generators = (
            ROOT / "references/zte-qemu-historical/make_zte_qemu_initramfs.py",
            ROOT / "tools/make_zte_qemu_initramfs.py",
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for suite, modules in suites.items():
                with self.subTest(suite=suite):
                    inputs = root / suite
                    inputs.mkdir()
                    for name in ("init", *modules):
                        (inputs / name).write_bytes((name + "\n").encode())
                    outputs = []
                    for index, generator in enumerate(generators):
                        directory = root / str(index) / suite
                        directory.mkdir(parents=True)
                        output = directory / "initramfs.cpio.gz"
                        subprocess.run(
                            [sys.executable, str(generator), "--suite", suite,
                             "--directory", str(inputs), "--output", str(output)],
                            check=True, capture_output=True,
                        )
                        outputs.append(output.read_bytes())
                    self.assertEqual(*outputs)


if __name__ == "__main__":
    unittest.main()
