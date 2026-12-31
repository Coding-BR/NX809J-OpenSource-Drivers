"""Host-only checks for normal paths. Never invoke the crash diagnostics."""
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("cc"), "host C compiler unavailable")
class QcomDloadModeTest(unittest.TestCase):
    def test_normal_and_restart_paths(self):
        src = (ROOT / "drivers/qcom-dload-mode/qcom-dload-mode.c").read_text()

        def section(start, end):
            a = src.index(start)
            return src[a:src.index(end, a)]

        harness = r"""
#include <assert.h>
#include <stddef.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#define pr_info(...) ((void)0)
#define pr_warn(...) ((void)0)
#define panic(...) abort()
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
#define NOTIFY_OK 1
#define REBOOT_WARM 1
enum qcom_download_mode { QCOM_DOWNLOAD_NODUMP=0, QCOM_DOWNLOAD_EDL=1,
    QCOM_DOWNLOAD_FULLDUMP=16, QCOM_DOWNLOAD_MINIDUMP=32 };
struct kernel_param { int *value; };
struct notifier_block { int unused; };
struct qcom_dload {
    struct notifier_block panic_nb, reboot_nb, restart_nb;
    int in_panic, in_reboot_edl;
};
static enum qcom_download_mode current_download_mode, dump_mode=QCOM_DOWNLOAD_FULLDUMP;
static int reboot_mode, sdi_calls, scm_calls, wdt_calls, mini_enabled=1;
static int msm_minidump_enabled(void) { return mini_enabled; }
static void qcom_scm_set_download_mode(enum qcom_download_mode mode) { scm_calls++; }
static int qcom_scm_disable_sdi(void) { sdi_calls++; return 0; }
static int zte_set_wdt_trigger_flag(void) { return ++wdt_calls; }
static int param_set_int(const char *v, const struct kernel_param *p) {
    if (!v || strcmp(v, "1")) return -EINVAL;
    *p->value=1; return 0;
}
"""
        harness += section("static int set_download_mode(", "static int set_dump_mode(")
        param = section("static int param_set_download_mode(", "\nmodule_param_call(")
        # The ARM64 break instruction is never executed in this host test.
        param = param.replace('asm volatile("brk #0x800");', "abort();")
        harness += param
        harness += section("static int qcom_dload_reboot(", "static void __iomem *map_prop_mem(")
        harness += r"""
int main(void) {
    struct qcom_dload d = {0};
    int value=0;
    struct kernel_param p = { &value };
    assert(param_set_download_mode("1", &p)==0 && value==1);
    assert(current_download_mode==QCOM_DOWNLOAD_FULLDUMP);
    assert(param_set_download_mode("bad", &p)==-EINVAL);
    assert(param_set_download_mode("wdtbark", &p)==-EPERM && wdt_calls==1);
    mini_enabled=0;
    assert(set_download_mode(QCOM_DOWNLOAD_MINIDUMP)==-ENODEV);
    mini_enabled=1;
    assert(qcom_dload_reboot(&d.reboot_nb, 0, NULL)==NOTIFY_OK);
    assert(current_download_mode==QCOM_DOWNLOAD_NODUMP);
    qcom_dload_reboot(&d.reboot_nb, 0, "edl");
    assert(current_download_mode==QCOM_DOWNLOAD_EDL && reboot_mode==REBOOT_WARM);
    qcom_dload_reboot(&d.reboot_nb, 0, "qcom_dload");
    assert(current_download_mode==QCOM_DOWNLOAD_FULLDUMP);
    int before=sdi_calls;
    qcom_dload_restart(&d.restart_nb, 0, NULL);
    assert(sdi_calls==before);
    d.in_reboot_edl=0;
    qcom_dload_restart(&d.restart_nb, 0, NULL);
    assert(sdi_calls==before+1 && current_download_mode==QCOM_DOWNLOAD_NODUMP);
    d.in_panic=1; before=sdi_calls;
    qcom_dload_restart(&d.restart_nb, 0, NULL);
    assert(sdi_calls==before);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "dload-test")
            subprocess.run(["cc", "-std=gnu11", "-x", "c", "-", "-o", exe],
                           input=harness, text=True, check=True)
            subprocess.run([exe], check=True)

    def test_pinned_sources_and_review(self):
        plan = json.loads((ROOT / "references/nx809j-qcom-dload-mode/sources.json").read_text())
        for entry in plan["files"]:
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                             entry["local_sha256"])
        report = json.loads((ROOT / "validation/qcom-dload-mode-source-review-candidate.json").read_text())
        providers = json.loads((ROOT / "validation/qcom-dload-mode-source/providers.json").read_text())
        self.assertEqual(report["stock_sha256"], plan["stock_sha256"])
        self.assertEqual(report["matching_import_crcs"], sum(map(len, providers["providers"].values())))
        self.assertFalse(report["device_test"])
