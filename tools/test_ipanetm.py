#!/usr/bin/env python3
"""Run the original IPA late-init functions with simulated provider calls."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    d = Path(temp)
    (d / "linux").mkdir()
    (d / "linux/init.h").write_text("#define __init\n#define __exit\n")
    (d / "linux/kernel.h").write_text(
        "#include <stdint.h>\n#include <stddef.h>\ntypedef uint8_t u8;\n"
        "#define pr_debug(...) ((void)0)\n#define pr_err(...) test_error()\n")
    (d / "linux/module.h").write_text(
        "#define fs_initcall(x)\n#define module_exit(x)\n"
        "#define MODULE_LICENSE(x)\n#define MODULE_DESCRIPTION(x)\n")
    (d / "linux/ipc_logging.h").write_text("int ipc_log_string(void *, const char *, ...);\n")
    (d / "test.c").write_text(r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int wwan_result, rndis_result, errors, logs, count;
static char events[16];
static int test_error(void) { return ++errors; }
int ipc_log_string(void *buf, const char *fmt, ...) {
    assert(buf && fmt); logs++; return 0;
}
int ipa3_wwan_platform_driver_register(void) { events[count++] = 'W'; return wwan_result; }
void ipa3_wwan_cleanup(void) { events[count++] = 'w'; }
int rndis_ipa_init_module(void) { events[count++] = 'R'; return rndis_result; }
void rndis_ipa_cleanup_module(void) { events[count++] = 'r'; }
#include "ipa_net.c"
static struct ipa3_context context;
struct ipa3_context *ipa3_ctx;
static void reset(void) {
    memset(events, 0, sizeof(events)); count = errors = logs = 0;
    wwan_result = rndis_result = 0;
    ipa3_ctx = &context; context.logbuf = (void *)1; context.logbuf_low = (void *)2;
}
int main(void) {
    reset(); assert(ipa_late_init() == 0 && !strcmp(events, "WR") && logs == 2 && !errors);
    reset(); wwan_result = -1;
    assert(ipa_late_init() == 0 && !strcmp(events, "WwR") && logs == 4 && errors == 1);
    reset(); rndis_result = -2;
    assert(ipa_late_init() == -2 && !strcmp(events, "WRr") && logs == 4 && errors == 1);
    reset(); wwan_result = -1; rndis_result = -2;
    assert(ipa_late_init() == -2 && !strcmp(events, "WwRr") && logs == 6 && errors == 2);
    reset(); ipa_late_exit(); assert(!strcmp(events, "wr") && logs == 2);
    reset(); ipa3_ctx = NULL; ipa_late_exit(); assert(!strcmp(events, "wr") && !logs);
    reset(); context.logbuf = NULL; ipa_late_exit(); assert(logs == 1);
    reset(); context.logbuf_low = NULL; ipa_late_exit(); assert(logs == 1);
    puts("PASS: 8 simulated IPA late init checks");
    return 0;
}
""")
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-I", str(d), "-I", str(root / "drivers/ipanetm"),
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
