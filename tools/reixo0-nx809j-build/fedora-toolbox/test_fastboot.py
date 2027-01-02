import unittest
from unittest.mock import patch, MagicMock
from contextlib import redirect_stdout
from io import StringIO
import nx809j_fastboot as fb


class Tests(unittest.TestCase):
    def test_variable(self):
        self.assertEqual(fb.variable("(bootloader) current-slot: a\r\nFinished", "current-slot"), "a")
        self.assertEqual(fb.variable("partition-size:boot_a: 0x6000000\n", "partition-size:boot_a"), "0x6000000")
        with self.assertRaises(ValueError):
            fb.variable("unknown variable", "unlocked")

    def test_number(self):
        self.assertEqual(fb.number("0x1000"), 4096)
        self.assertEqual(fb.number("4096"), 4096)

    def test_no_device(self):
        obj = fb.Fastboot.__new__(fb.Fastboot)
        obj.run = lambda *a, **kw: ""
        with self.assertRaises(ValueError):
            obj.preflight(1)

    def test_locked_device(self):
        obj = fb.Fastboot.__new__(fb.Fastboot)
        obj.run = lambda *a, **kw: "serial\tfastboot\n"
        obj.getvar = lambda key: {"product": "canoe", "unlocked": "no"}[key]
        with self.assertRaisesRegex(ValueError, "desbloqueado"):
            obj.preflight(1)

    def test_userdata_does_not_flash_boot(self):
        device = MagicMock()
        device.preflight.return_value = ("serial", "a", 100, 200)
        with patch.object(fb, "Fastboot", return_value=device), \
             patch.object(fb.images, "validate", return_value=100), \
             patch("sys.argv", ["script", "userdata"]), \
             patch("builtins.input", return_value="APAGAR"), redirect_stdout(StringIO()):
            fb.main()
        device.run.assert_called_once_with(["flash", "userdata", str(fb.images.DATA)], flash=True)

    def test_cancel_does_not_flash(self):
        device = MagicMock()
        device.preflight.return_value = ("serial", "a", 100, 200)
        with patch.object(fb, "Fastboot", return_value=device), \
             patch.object(fb.images, "validate", return_value=100), \
             patch("sys.argv", ["script", "install"]), \
             patch("builtins.input", return_value=""), redirect_stdout(StringIO()):
            fb.main()
        device.run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
