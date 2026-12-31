# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "haptic_probe", ROOT / "tools/probe_haptic_86938_oneplus.py")
PROBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROBE)


class RichtapPortTests(unittest.TestCase):
    def test_replaces_helper_and_active_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            source = module / "haptic_hv.c"
            source.write_text("static void haptic_clean_buf(struct aw_haptic *h, int s)\n"
                              "{\n\twhile (s) { s--; }\n}\n"
                              "void run(void) { haptic_clean_buf(aw_haptic, MMAP_BUF_DATA_INVALID); }\n")
            PROBE.apply_nx809j_richtap_clean(module)
            result = source.read_text()
            self.assertIn('#include "nx809j_richtap_clean_buf.h"', result)
            self.assertIn("richtap_clean_buf(aw_haptic);", result)
            self.assertNotIn("haptic_clean_buf(", result)
            self.assertEqual((module / "nx809j_richtap_clean_buf.h").read_bytes(),
                             (ROOT / "drivers/haptic_86938_review/nx809j_richtap_clean_buf.h").read_bytes())

    def test_rejects_unexpected_call_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text(
                "static void haptic_clean_buf(struct aw_haptic *h, int s)\n{ }\n")
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_clean(module)


class RichtapFilePortTests(unittest.TestCase):
    def test_stages_callbacks_without_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text("/* base */\n")
            PROBE.apply_nx809j_richtap_file_ops(module)
            source = (module / "haptic_hv.c").read_text()
            self.assertIn('#include "nx809j_richtap_file_ops.h"', source)
            self.assertTrue((module / "nx809j_richtap_file_ops.h").exists())
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_file_ops(module)

    def test_rejects_existing_callbacks(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text("static int richtap_file_open(void);")
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_file_ops(module)


class RichtapMmapPortTests(unittest.TestCase):
    def test_stages_mmap_and_zeroes_backing_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            source = module / "haptic_hv.c"
            source.write_text("__get_free_pages(GFP_KERNEL, RICHTAP_MMAP_PAGE_ORDER)")
            PROBE.apply_nx809j_richtap_mmap(module)
            result = source.read_text()
            self.assertIn("GFP_KERNEL | __GFP_ZERO", result)
            self.assertIn('#include "nx809j_richtap_mmap.h"', result)
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_mmap(module)

    def test_rejects_unknown_allocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text("unknown allocation")
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_mmap(module)


class RichtapStopPortTests(unittest.TestCase):
    def test_stages_separate_work_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text(
                "static int aac_init(struct aw_haptic *aw_haptic)\n"
                "{\n\tINIT_WORK(&aw_haptic->haptic_rtp_work, rtp_work_proc);\n}\n")
            (module / "haptic_hv.h").write_text("\tstruct work_struct haptic_rtp_work;\n")
            PROBE.apply_nx809j_richtap_stop(module)
            self.assertIn("richtap_stop_work;", (module / "haptic_hv.h").read_text())
            self.assertIn("INIT_WORK(&aw_haptic->richtap_stop_work, richtap_stop_work);",
                          (module / "haptic_hv.c").read_text())
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_stop(module)

    def test_rejects_unexpected_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text("unknown")
            (module / "haptic_hv.h").write_text("unknown")
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_stop(module)


class RichtapRtpStartPortTests(unittest.TestCase):
    def test_stages_unregistered_start_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            source = module / "haptic_hv.c"
            source.write_text("/* base */")
            PROBE.apply_nx809j_richtap_rtp_start(module)
            self.assertIn('#include "nx809j_richtap_rtp_start.h"', source.read_text())
            self.assertTrue((module / "nx809j_richtap_rtp_start.h").exists())
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_rtp_start(module)


class RichtapFifoPortTests(unittest.TestCase):
    def test_stages_cursor_and_initialization(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text(
                "static int aac_init(struct aw_haptic *aw_haptic)\n"
                "{\n\t\ttemp->kernel_next = aw_haptic->start_buf;\n}\n")
            (module / "haptic_hv.h").write_text("\tbool haptic_rtp_mode;\n")
            PROBE.apply_nx809j_richtap_fifo(module)
            self.assertIn("richtap_current_buf;", (module / "haptic_hv.h").read_text())
            self.assertIn("aw_haptic->richtap_current_buf = aw_haptic->start_buf;",
                          (module / "haptic_hv.c").read_text())
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_fifo(module)

    def test_rejects_unknown_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            (module / "haptic_hv.c").write_text("unknown")
            (module / "haptic_hv.h").write_text("unknown")
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_fifo(module)


class RichtapSimpleIoctlPortTests(unittest.TestCase):
    def test_stages_unregistered_subset_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            source = module / "haptic_hv.c"
            source.write_text("/* base */\n")
            PROBE.apply_nx809j_richtap_simple_ioctl(module)
            self.assertIn('#include "nx809j_richtap_simple_ioctl.h"', source.read_text())
            self.assertEqual((module / "nx809j_richtap_simple_ioctl.h").read_bytes(),
                             (ROOT / "drivers/haptic_86938_review/nx809j_richtap_simple_ioctl.h").read_bytes())
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_simple_ioctl(module)


class RichtapPlaybackPortTests(unittest.TestCase):
    def test_stages_worker_after_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            source = module / "haptic_hv.c"
            source.write_text('#include "nx809j_richtap_rtp_start.h"\n'
                              '#include "nx809j_richtap_fifo.h"\n')
            PROBE.apply_nx809j_richtap_rtp_work(module)
            self.assertIn('#include "nx809j_richtap_rtp_work.h"', source.read_text())
            self.assertEqual((module / "nx809j_richtap_rtp_work.h").read_bytes(),
                             (ROOT / "drivers/haptic_86938_review/nx809j_richtap_rtp_work.h").read_bytes())
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_rtp_work(module)

    def test_requires_both_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp)
            source = module / "haptic_hv.c"
            source.write_text('#include "nx809j_richtap_rtp_start.h"\n')
            with self.assertRaises(ValueError):
                PROBE.apply_nx809j_richtap_rtp_work(module)
            self.assertFalse((module / "nx809j_richtap_rtp_work.h").exists())


if __name__ == "__main__":
    unittest.main()
